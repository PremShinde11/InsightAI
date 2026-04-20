import logging
import asyncio
import threading
import pandas as pd
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from ..models.message import ChatMessage
from ..models.notebook import NotebookCell
from ..models.insight import GeneratedInsight
from ..providers.registry import get_provider, ProviderType
from ..providers.connection_manager import get_connection_manager
import uuid
import json
import re

from .sandbox import sandbox
from ..utils.prompts import CHAT_AGENT_SYSTEM_PROMPT, CHAT_AGENT_SYNTHESIS_PROMPT
import os

logger = logging.getLogger(__name__)
connection_manager = get_connection_manager()

class ChatAgent:
    def __init__(self):
        # We now resolve the provider per-request for dynamic switching.
        # Track active asyncio tasks so /cancel can forcefully stop in-flight chat work.
        self._task_lock = threading.Lock()
        self._active_tasks: Dict[str, asyncio.Task] = {}

    def cancel_chat(self, session_id: str) -> bool:
        """Cancel active chat request for session."""
        cancelled = connection_manager.cancel(session_id)
        with self._task_lock:
            task = self._active_tasks.get(session_id)

        if task and not task.done():
            task.cancel()
            cancelled = True

        return cancelled

    async def answer(self, session_id: str, user_query: str, db: Session, provider_type: ProviderType = ProviderType.LOCAL):
        """
        Answers a user query using the LLM and potentially generating code.
        """
        from ..models.session import AnalysisSession
        session = db.query(AnalysisSession).filter(AnalysisSession.id == session_id).first()
        
        provider = get_provider(provider_type)
        connection_manager.clear_cancelled(session_id)

        current_task = asyncio.current_task()
        if current_task is not None:
            with self._task_lock:
                self._active_tasks[session_id] = current_task

        # 1. Fetch data context
        file_path = session.file_path
        # We need to load the df to pass to the sandbox later if needed
        # In a real app, we might want to cache this in memory
        df = self._load_df(file_path)
        dataset_context = self._build_dataset_context(
            df=df,
            row_count=session.row_count,
            col_count=session.col_count,
            classification=session.classification or {}
        )

        system_prompt = f"{CHAT_AGENT_SYSTEM_PROMPT}\n\nDATASET CONTEXT:\n{dataset_context}"
        recent_chat_context = self._build_recent_chat_context(db=db, session_id=session_id, limit=6)
        if recent_chat_context:
            user_prompt = (
                "RECENT CHAT HISTORY (most recent first):\n"
                f"{recent_chat_context}\n\n"
                "CURRENT USER QUERY:\n"
                f"{user_query}"
            )
        else:
            user_prompt = user_query
        
        # 2. Add user message to DB
        user_msg = ChatMessage(
            id=str(uuid.uuid4()),
            session_id=session_id,
            role="user",
            content=user_query
        )
        db.add(user_msg)
        
        try:
            # 3. Generate response from LLM
            # We rely on prompt engineering and our robust manual parser instead of API-level json_mode
            # because some models/providers throw HTTP 400/500 if they emit markdown while constrained
            try:
                raw_response = await provider.generate(
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    json_mode=False,
                    session_id=session_id
                )
            except Exception as llm_exc:
                # If Gemini is rate-limited/quota-limited, degrade gracefully to local provider.
                msg = str(llm_exc)
                if provider_type == ProviderType.GEMINI and (
                    "RESOURCE_EXHAUSTED" in msg or "429" in msg or "rate limit" in msg.lower()
                ):
                    logger.warning("Gemini unavailable (%s). Falling back to local provider.", msg)
                    provider = get_provider(ProviderType.LOCAL)
                    raw_response = await provider.generate(
                        system_prompt=system_prompt,
                        user_prompt=user_prompt,
                        json_mode=False,
                        session_id=session_id
                    )
                else:
                    raise

            if connection_manager.is_cancelled(session_id):
                raise asyncio.CancelledError()
            
            # 4. Parse response
            thought = ""
            code_to_run = ""
            final_answer = ""

            parsed = self._parse_agent_payload(raw_response)
            if parsed:
                thought = str(parsed.get("thought") or "")
                code_to_run = str(parsed.get("code") or "")
                final_answer = str(parsed.get("answer") or "").strip()
            else:
                logger.info("Could not parse structured agent payload; using text fallback")
                final_answer = self._sanitize_text_fallback(raw_response)

            code_to_run = self._sanitize_generated_code(code_to_run)
            if self._should_use_code(user_query) and not code_to_run:
                code_to_run = self._build_fallback_code(user_query, df)

            # 5. Execute code if provided
            sandbox_res = None
            if code_to_run:
                sandbox_res = sandbox.execute(code_to_run, df)

            if code_to_run and sandbox_res:
                final_answer = await self._synthesize_answer_with_results(
                    provider=provider,
                    user_query=user_query,
                    dataset_context=dataset_context,
                    code_to_run=code_to_run,
                    sandbox_res=sandbox_res,
                    fallback_answer=final_answer,
                    session_id=session_id
                )

            if connection_manager.is_cancelled(session_id):
                raise asyncio.CancelledError()

            final_answer = self._render_final_answer(final_answer, raw_response, sandbox_res)

            # 6. Add assistant message to DB
            metadata = {
                "thought": thought,
                "code": code_to_run,
                "sandbox_result": sandbox_res if sandbox_res else None
            }
            
            assistant_msg = ChatMessage(
                id=str(uuid.uuid4()),
                session_id=session_id,
                role="assistant",
                content=final_answer,
                metadata=metadata
            )
            db.add(assistant_msg)
            
            # 7. Bridge to Notebook
            if code_to_run:
                outputs = []
                if sandbox_res:
                    # Add all outputs for explainability
                    if sandbox_res.get("stdout"):
                        outputs.append({"output_type": "text", "data": sandbox_res["stdout"]})
                    if sandbox_res.get("data_summary"):
                        outputs.append({"output_type": "stream", "data": str(sandbox_res["data_summary"])})
                    if sandbox_res.get("chart_spec"):
                        # Capture chart with full spec for rendering
                        outputs.append({"output_type": "chart", "data": sandbox_res["chart_spec"]})
                    if sandbox_res.get("error"):
                        outputs.append({"output_type": "error", "data": sandbox_res["error"]})

                cell = NotebookCell(
                    id=str(uuid.uuid4()),
                    session_id=session_id,
                    cell_type="code",
                    source=code_to_run,
                    outputs=outputs,
                    status="success" if sandbox_res and sandbox_res["success"] else "error",
                    execution_order=db.query(NotebookCell).filter(NotebookCell.session_id == session_id).count() + 1
                )
                db.add(cell)

                # Make chat-generated charts visible on dashboard too.
                if sandbox_res and sandbox_res.get("success") and sandbox_res.get("chart_spec"):
                    self._persist_chart_insight(session_id, sandbox_res["chart_spec"], user_query, db)
            else:
                cell = NotebookCell(
                    id=str(uuid.uuid4()),
                    session_id=session_id,
                    cell_type="markdown",
                    source=f"### Question: {user_query}\n{final_answer}",
                    execution_order=db.query(NotebookCell).filter(NotebookCell.session_id == session_id).count() + 1
                )
                db.add(cell)
            
            db.commit()
            return {
                "answer": final_answer,
                "code": code_to_run or None,
                "sandbox_result": sandbox_res if sandbox_res else None
            }
            
        except asyncio.CancelledError:
            logger.info(f"Chat cancelled for session {session_id}")
            db.rollback()
            connection_manager.clear_cancelled(session_id)
            raise
        except Exception as e:
            logger.error(f"Chat failed: {e}")
            db.rollback()
            raise e
        finally:
            with self._task_lock:
                active = self._active_tasks.get(session_id)
                if active is current_task:
                    self._active_tasks.pop(session_id, None)

    def _load_df(self, file_path: str) -> pd.DataFrame:
        ext = os.path.splitext(file_path)[1].lower()
        if ext == '.csv': return pd.read_csv(file_path)
        if ext == '.json': return pd.read_json(file_path)
        if ext == '.xlsx': return pd.read_excel(file_path)
        if ext == '.parquet': return pd.read_parquet(file_path)
        return pd.DataFrame()

    def _build_dataset_context(self, df: pd.DataFrame, row_count: int, col_count: int, classification: Dict[str, Any]) -> str:
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        missing_pct = (df.isna().mean() * 100).round(2).to_dict()

        profile = {
            "rows": row_count,
            "cols": col_count,
            "column_names": list(df.columns),
            "numeric_columns": numeric_cols,
            "missing_pct": missing_pct,
            "classification": classification,
        }

        if numeric_cols:
            try:
                profile["numeric_summary"] = df[numeric_cols].describe().round(4).to_dict()
            except Exception:
                profile["numeric_summary"] = {}

        return json.dumps(profile, default=str)

    def _build_recent_chat_context(self, db: Session, session_id: str, limit: int = 6) -> str:
        """Build compact multi-turn chat context from recent messages for prompt grounding."""
        history = (
            db.query(ChatMessage)
            .filter(ChatMessage.session_id == session_id)
            .order_by(ChatMessage.created_at.desc())
            .limit(limit)
            .all()
        )
        if not history:
            return ""

        lines = []
        for msg in history:
            role = (msg.role or "unknown").upper()
            content = (msg.content or "").strip().replace("\n", " ")
            if len(content) > 400:
                content = f"{content[:400]}..."
            lines.append(f"{role}: {content}")

        return "\n".join(lines)

    def _should_use_code(self, user_query: str) -> bool:
        q = (user_query or "").lower()
        analysis_terms = [
            "correlation", "correlat", "plot", "graph", "chart", "trend", "distribution",
            "outlier", "anomaly", "compare", "comparison", "insight", "analysis", "regression",
            "scatter", "bar", "line", "histogram", "pie"
        ]
        return any(term in q for term in analysis_terms)

    def _sanitize_generated_code(self, code: str) -> str:
        if not code:
            return code
        # statsmodels is not guaranteed in sandbox; keep chart generation dependency-light.
        code = re.sub(r",\s*trendline\s*=\s*['\"]ols['\"]", "", code, flags=re.IGNORECASE)
        code = re.sub(r"trendline\s*=\s*['\"]ols['\"]\s*,\s*", "", code, flags=re.IGNORECASE)
        return code

    def _normalize_name(self, text: str) -> str:
        return re.sub(r"[^a-z0-9]", "", (text or "").lower())

    def _find_column_in_query(self, query: str, columns: list[str]) -> Optional[str]:
        qn = self._normalize_name(query)
        for c in columns:
            if self._normalize_name(c) and self._normalize_name(c) in qn:
                return c
        return None

    def _build_fallback_code(self, user_query: str, df: pd.DataFrame) -> str:
        q = (user_query or "").lower()
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        all_cols = df.columns.tolist()

        if "correlation" in q or "corelation" in q:
            return (
                "numerical_cols = df.select_dtypes(include=np.number).columns\n"
                "if len(numerical_cols) < 2:\n"
                "    result = 'Not enough numerical columns (at least 2) for correlation analysis.'\n"
                "else:\n"
                "    corr = df[numerical_cols].corr()\n"
                "    pairs = corr.unstack().sort_values(ascending=False)\n"
                "    pairs = pairs[pairs.index.get_level_values(0) != pairs.index.get_level_values(1)]\n"
                "    pairs = pairs[pairs.index.map(lambda x: x[0] < x[1])]\n"
                "    top_pos = pairs.head(5).round(4).to_dict()\n"
                "    top_neg = pairs.sort_values().head(5).round(4).to_dict()\n"
                "    result = {'top_positive': top_pos, 'top_negative': top_neg, 'matrix': corr.round(4).to_dict()}\n"
                "    fig = px.imshow(corr, text_auto=True, title='Correlation Matrix')"
            )

        if any(k in q for k in ["plot", "graph", "chart", "scatter", "line", "bar"]):
            x_col = self._find_column_in_query(user_query, all_cols)
            y_col = None

            split_tokens = [" as per ", " by ", " vs ", " versus ", " against "]
            for token in split_tokens:
                if token in q:
                    left, right = user_query.lower().split(token, 1)
                    y_col = self._find_column_in_query(left, all_cols)
                    x_col = self._find_column_in_query(right, all_cols) or x_col
                    break

            if not y_col:
                for c in numeric_cols:
                    if c != x_col:
                        y_col = c
                        break

            if x_col and y_col:
                return (
                    f"fig = px.scatter(df, x='{x_col}', y='{y_col}', title='{y_col} vs {x_col}')\n"
                    f"result = df[[\"{x_col}\", \"{y_col}\"]].describe().round(3).to_dict()"
                )

        return ""

    async def _synthesize_answer_with_results(
        self,
        provider,
        user_query: str,
        dataset_context: str,
        code_to_run: str,
        sandbox_res: Dict[str, Any],
        fallback_answer: str,
        session_id: Optional[str] = None,
    ) -> str:
        if not sandbox_res:
            return fallback_answer

        execution_payload = {
            "question": user_query,
            "code": code_to_run,
            "execution_success": sandbox_res.get("success"),
            "stdout": sandbox_res.get("stdout"),
            "error": sandbox_res.get("error"),
            "data_summary": sandbox_res.get("data_summary"),
            "has_chart": sandbox_res.get("chart_spec") is not None,
        }

        try:
            raw = await provider.generate(
                system_prompt=f"{CHAT_AGENT_SYNTHESIS_PROMPT}\n\nDATASET CONTEXT:\n{dataset_context}",
                user_prompt=json.dumps(execution_payload, default=str),
                max_tokens=900,
                temperature=0.1,
                json_mode=False,
                session_id=session_id,
            )
            parsed = self._parse_agent_payload(raw)
            if parsed and parsed.get("answer"):
                return str(parsed["answer"]).strip()

            try:
                obj = json.loads(raw)
                if isinstance(obj, dict) and obj.get("answer"):
                    return str(obj["answer"]).strip()
            except Exception:
                pass
        except Exception as e:
            logger.info(f"Synthesis pass failed, using fallback answer: {e}")

        if sandbox_res.get("success") and sandbox_res.get("data_summary") is not None:
            return f"I ran the analysis successfully. Key result:\n\n{json.dumps(sandbox_res.get('data_summary'), indent=2, default=str)}"

        if sandbox_res.get("error"):
            return "I could not execute that analysis as requested. Please verify the column names or ask me to list available columns first."

        return fallback_answer

    def _persist_chart_insight(self, session_id: str, chart_spec: Dict[str, Any], user_query: str, db: Session) -> None:
        title_obj = ((chart_spec or {}).get("layout") or {}).get("title")
        if isinstance(title_obj, dict):
            title = title_obj.get("text")
        else:
            title = title_obj
        title = title or "Chat Generated Chart"

        max_priority = db.query(GeneratedInsight).filter(GeneratedInsight.session_id == session_id).count() + 1
        chart_insight = GeneratedInsight(
            id=str(uuid.uuid4()),
            session_id=session_id,
            type="chart",
            title=title,
            description=f"Generated from chat query: {user_query}",
            chart_spec=chart_spec,
            priority=max_priority,
            confidence=0.9,
        )
        db.add(chart_insight)

    def _parse_agent_payload(self, raw_response: str) -> Optional[Dict[str, Any]]:
        """Parse LLM output into a dict with keys like thought/code/answer."""
        text = (raw_response or "").strip()
        if not text:
            return None

        candidates = [text]

        # Extract content from fenced blocks first.
        fenced = re.findall(r"```(?:json)?\s*(.*?)\s*```", text, flags=re.IGNORECASE | re.DOTALL)
        candidates.extend(fenced)

        # Extract first balanced JSON object from surrounding prose.
        start = text.find("{")
        if start != -1:
            depth = 0
            for i in range(start, len(text)):
                if text[i] == "{":
                    depth += 1
                elif text[i] == "}":
                    depth -= 1
                    if depth == 0:
                        candidates.append(text[start:i + 1])
                        break

        for chunk in candidates:
            try:
                obj = json.loads(chunk.strip())
                if isinstance(obj, dict):
                    return obj
            except Exception:
                continue

        return None

    def _sanitize_text_fallback(self, raw_response: str) -> str:
        """Avoid leaking raw JSON/thought payloads to the user."""
        text = (raw_response or "").strip()
        if not text:
            return "I could not generate a response for that request."

        # If we can extract just an answer string pattern, prefer it.
        answer_match = re.search(r'"answer"\s*:\s*"(.*?)"\s*(?:,|})', text, flags=re.DOTALL)
        if answer_match:
            candidate = answer_match.group(1)
            return candidate.encode("utf-8").decode("unicode_escape").strip()

        # Remove markdown fences and return plain text fallback.
        cleaned = re.sub(r"```(?:json)?", "", text, flags=re.IGNORECASE).replace("```", "").strip()
        return cleaned or "I completed the analysis, but could not format the response cleanly."

    def _render_final_answer(self, answer: str, raw_response: str, sandbox_res: Optional[Dict[str, Any]]) -> str:
        """Render final user-facing answer with sandbox placeholders resolved."""
        final_answer = (answer or "").strip()

        if not final_answer:
            final_answer = self._sanitize_text_fallback(raw_response)

        if sandbox_res and sandbox_res.get("success"):
            summary = sandbox_res.get("data_summary")
            if "{{result}}" in final_answer:
                replacement = summary if summary is not None else "(no result produced)"
                if not isinstance(replacement, str):
                    replacement = json.dumps(replacement, indent=2, default=str)
                final_answer = final_answer.replace("{{result}}", replacement)

            if (not final_answer or final_answer == "(no result produced)") and summary is not None:
                if isinstance(summary, str):
                    final_answer = summary
                else:
                    final_answer = json.dumps(summary, indent=2, default=str)

        return final_answer.strip()

chat_agent = ChatAgent()
