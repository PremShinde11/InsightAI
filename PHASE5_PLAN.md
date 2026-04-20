# Phase 5 Implementation Plan
**Status**: Planning → Ready for Sprint 1  
**Last Updated**: 2026-04-20  
**Target Completion**: 4 weeks (6 sprints)

---

## Executive Summary

Transform the analytics-api from **single-file analysis → multi-file capable**, add **forceful LM Studio kill-switch**, implement **Power BI-style drag/drop dashboard**, **collapsible chat blob UI**, and **multi-format export pipeline** (PDF/HTML/CSV).

**Key Metrics**:
- 33 tasks across 6 sprints
- 6 new backend files, 5 new frontend files
- 12 modified files
- No breaking changes to current APIs

---

## Sprint 1: Kill Switch + Request Tracking (Foundation)
**Duration**: 3-4 hours | **Status**: Ready to Start  
**Goal**: Implement forceful cancellation of LM Studio requests

### Tasks
- [ ] **S1-1**: Create `app/providers/connection_manager.py`
  - Thread-safe registry: `{session_id: httpx.Request}`
  - Methods: `register(session_id, request)`, `unregister(session_id)`, `cancel_by_session(session_id)`
  - Use Python `threading.Lock()` for thread safety

- [ ] **S1-2**: Modify `app/providers/lm_studio.py`
  - Capture httpx request object in `generate()` method
  - Store reference using ConnectionManager
  - Add cleanup in finally block

- [ ] **S1-3**: Modify `app/engine/chat_agent.py`
  - Import ConnectionManager singleton
  - Register request ID before LLM call
  - Unregister after (success or failure)

- [ ] **S1-4**: Add cancellation endpoint in `app/routers/chat.py`
  - `POST /api/chat/{session_id}/cancel`
  - Calls `ConnectionManager.cancel_by_session(session_id)`
  - Returns: `{"status": "cancelled" | "not_found"}`

- [ ] **S1-5**: Update `frontend/src/components/ChatPanel.jsx`
  - Add "⏹ Stop" button next to send button (disabled during waiting)
  - On click: `POST /api/chat/{session_id}/cancel`
  - Show loading spinner on click
  - Disable send button during cancel request

### Verification
```
✓ Stop button cancels running LM Studio request within 1 second
✓ Session ID correctly registered/unregistered
✓ No memory leaks (connections cleaned up after cancel)
```

### Dependencies
None (can run immediately)

---

## Sprint 2: Multi-file Support (Session Expansion)
**Duration**: 4-5 hours | **Status**: Blocked on Sprint 1  
**Goal**: Enable multi-file uploads with merge capabilities

### Tasks
- [ ] **S2-1**: Modify `app/models/session.py`
  - Change `file_path: str` → `files: list[str]` (JSON array)
  - Add `file_count: int`
  - Add `merged_shape: dict` (e.g., `{"rows": 1000, "cols": 25}`)
  - Add `merge_strategy: str` (enum: "concat", "join" — default: "concat")
  - DB migration needed (add new columns, backfill existing sessions)

- [ ] **S2-2**: Modify `app/services/preprocessing.py`
  - Add `merge_dataframes(dataframes: list[DataFrame], strategy: str) -> DataFrame`
  - Concat: `pd.concat(dataframes, axis=0, ignore_index=True)`
  - Join (future): `dataframes[0].merge(dataframes[1], on=key, how='outer')`
  - Validate no data corruption

- [ ] **S2-3**: Add multi-file upload endpoint in `app/routers/upload.py`
  - `POST /api/upload/multi`
  - Accept: `files: list[UploadFile]`, `merge_strategy: str` (optional)
  - Validate each file independently
  - Merge using strategy
  - Save merged CSV to data/ folder
  - Return Session with merged metadata

- [ ] **S2-4**: Update `frontend/src/components/UploadView.jsx`
  - Enable multi-file drag-drop (accept multiple files)
  - Show preview: "Merging 3 files... → 2500 rows × 18 cols"
  - Change endpoint call to `POST /api/upload/multi`
  - Validate total size < 500MB

- [ ] **S2-5**: Extend `app/engine/data_analyzer.py`
  - Classify merged dataset (union of all column types)
  - Generate insights on merged data

### Verification
```
✓ Upload 2-3 CSV files; verify merged shape in session metadata
✓ Merged dataset appears in analysis with correct row/col counts
✓ Column types correctly inferred (union of all files)
✓ No data loss during merge (verify row count = sum of input rows for concat)
```

### Dependencies
Depends on: Sprint 1 (independent, but good to complete together)

---

## Sprint 3: API Key Management (Settings Enhancement)
**Duration**: 2-3 hours | **Status**: Blocked on Sprint 1  
**Goal**: Allow runtime configuration of LLM providers

### Tasks
- [ ] **S3-1**: Create `app/routers/settings.py`
  - `POST /api/settings/update` endpoint
  - Accept: provider_type, api_key, url, timeout
  - Validate each key with test call (Gemini or LM Studio)
  - Save to environment variables or config file
  - Return: `{"status": "success" | "failed", "message": "..."}`

- [ ] **S3-2**: Create `app/schemas/settings.py`
  ```python
  class SettingsUpdate(BaseModel):
      provider_type: str  # "gemini" | "lm_studio"
      api_key: Optional[str] = None
      lm_studio_url: Optional[str] = None
      lm_studio_timeout: Optional[int] = None
  ```

- [ ] **S3-3**: Create `frontend/src/components/SettingsView.jsx`
  - Editable input fields for:
    - GEMINI_API_KEY (password field)
    - LM_STUDIO_BASE_URL (text field)
    - LM_STUDIO_TIMEOUT (number field)
  - "Test Connection" button → calls backend
  - Show ✓ (green) or ✗ (red) feedback
  - "Save" button to persist

- [ ] **S3-4**: Update `app/main.py`
  - Include settings router: `app.include_router(settings.router)`

### Verification
```
✓ Update Gemini API key, test call succeeds with new key
✓ Update LM Studio URL, test call succeeds with new URL
✓ Invalid key shows error message
✓ Settings persist across app restart
```

### Dependencies
Depends on: Sprint 1 (independent)

---

## Sprint 4: Dashboard Power BI-style (Drag/Drop)
**Duration**: 4-5 hours | **Status**: Blocked on Sprint 2  
**Goal**: Implement drag-drop-resize-delete dashboard with persistence

### Tasks
- [ ] **S4-1**: Install `react-grid-layout` in frontend
  ```bash
  cd frontend && npm install react-grid-layout
  ```

- [ ] **S4-2**: Modify `frontend/src/components/DashboardView.jsx`
  - Wrap chart grid in `<GridLayout>`
  - Make charts draggable + resizable
  - Add delete icon (🗑️) to each chart card
  - On delete: call `DELETE /api/insights/{insight_id}`
  - On layout change: call `POST /api/dashboard/{session_id}/layout` (with debounce)
  - On load: fetch layout from backend

- [ ] **S4-3**: Create `app/models/layout.py`
  ```python
  class DashboardLayout(Base):
      id: str = Column(String, primary_key=True)
      session_id: str = Column(String, ForeignKey("session.session_id"))
      layout_config: dict = Column(JSON)  # {insight_id: {x, y, w, h}}
      created_at: datetime = Column(DateTime, default=datetime.utcnow)
      updated_at: datetime = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
  ```

- [ ] **S4-4**: Create `app/routers/dashboard.py` (or extend existing)
  - `GET /api/dashboard/{session_id}/layout`
    - Fetch DashboardLayout record
    - Return layout_config or empty object if not found
  
  - `POST /api/dashboard/{session_id}/layout`
    - Accept: layout_config dict
    - Upsert DashboardLayout
    - Return: `{"status": "saved"}`
  
  - `DELETE /api/insights/{insight_id}`
    - Soft-delete or hard-delete insight
    - Remove from any layout configurations
    - Return: `{"status": "deleted"}`

- [ ] **S4-5**: Modify `frontend/src/App.jsx`
  - On session load, fetch layout: `GET /api/dashboard/{session_id}/layout`
  - Pass layout to DashboardView
  - Pass onLayoutChange handler to DashboardView

### Verification
```
✓ Drag chart to new position; position saved after reload
✓ Resize chart; new size saved after reload
✓ Delete chart; chart removed from UI and DB
✓ Fresh session has empty layout (default grid positioning)
✓ Multiple sessions have independent layouts
```

### Dependencies
Depends on: Sprint 2 (multi-file support provides more data to visualize)

---

## Sprint 5: Chat Repositioning + Collapsible Blob (UI Restructure)
**Duration**: 4-5 hours | **Status**: Blocked on Sprint 1  
**Goal**: Move chat to right column with collapse → blob animation

### Tasks
- [ ] **S5-1**: Install `framer-motion` in frontend
  ```bash
  cd frontend && npm install framer-motion
  ```

- [ ] **S5-2**: Restructure `frontend/src/components/Layout.jsx`
  - Remove mobile overlay chat pattern
  - Desktop: Chat always in right column with resize handle
  - Mobile: Chat in full-width right column by default (below main content)
  - Add `useRef()` for resize tracking

- [ ] **S5-3**: Create `frontend/src/components/ChatBlob.jsx`
  - Minimized circle (60px) in bottom-right corner
  - Show unread message count badge
  - Click to expand chat
  - Framer Motion:
    - Collapse animation: scale down + fade + slide to corner
    - Expand animation: reverse with spring effect
  - Keyboard: Escape to collapse

- [ ] **S5-4**: Modify `frontend/src/components/ChatPanel.jsx`
  - Add collapse button in header (⟪ or ✕)
  - On click: emit event or call prop `onCollapse()`
  - Preserve message history in React state during collapse
  - Show "X new messages" badge on blob

- [ ] **S5-5**: Update `frontend/src/App.jsx`
  - Manage `chatCollapsed` state at app level
  - Pass to Layout: `<Layout chatCollapsed={chatCollapsed} onChatCollapse={...} />`
  - Pass to ChatPanel: `onCollapse={() => setChatCollapsed(true)}`

- [ ] **S5-6**: Add mobile responsiveness CSS
  - `@media (max-width: 768px)`:
    - Chat collapses by default (blob visible)
    - Dashboard takes full width
    - Tap blob to open full-screen chat overlay
  - `@media (max-width: 360px)`:
    - Blob repositioned to avoid bottom navigation

### Verification
```
✓ Click collapse button; chat animates to blob (smooth)
✓ Click blob; chat animates back (preserves message history)
✓ Message history intact after collapse/expand cycle
✓ Mobile (< 768px): Chat collapsed by default, blob visible
✓ Blob doesn't overlap critical UI elements
```

### Dependencies
Depends on: Sprint 1 (independent UI work, but good to do after core kill-switch)

---

## Sprint 6: Export Pipeline + Polish (Output & Final UX)
**Duration**: 6-7 hours | **Status**: Blocked on Sprint 5  
**Goal**: Implement multi-format export with final polish passes

### Tasks
- [ ] **S6-1**: Install export dependencies
  ```bash
  pip install weasyprint openpyxl
  ```

- [ ] **S6-2**: Create `app/services/export_service.py`
  ```python
  class ExportService:
      async def to_html(self, session_id: str) -> str
      async def to_pdf(self, session_id: str) -> bytes
      async def to_csv(self, session_id: str) -> bytes
  ```

- [ ] **S6-3**: Implement HTML export
  - Loop through insights for session
  - Render each chart as static image (Plotly chart → PNG via kaleido)
  - Build HTML template with:
    - Session metadata (date, file count, rows/cols)
    - Raw data summary table (first 10 rows)
    - Insights section (organized by type: anomalies, clustering, etc.)
    - Charts embedded as base64 images

- [ ] **S6-4**: Implement PDF export
  - Call `to_html()`
  - Convert HTML → PDF using `weasyprint`
  - Return PDF bytes

- [ ] **S6-5**: Implement CSV export
  - Use `openpyxl` to create multi-sheet workbook:
    - Sheet 1 "Summary": session metadata, analysis date, model used
    - Sheet 2 "Data": raw merged dataset (all rows)
    - Sheet 3 "Insights": type, findings, confidence (if available)
  - Return XLSX bytes

- [ ] **S6-6**: Create export endpoint in `app/routers/export.py`
  ```python
  @router.post("/api/sessions/{session_id}/export")
  async def export_session(session_id: str, format: str):
      # format: "html" | "pdf" | "csv"
      service = ExportService()
      if format == "html":
          content = await service.to_html(session_id)
          return FileResponse(..., media_type="text/html")
      elif format == "pdf":
          content = await service.to_pdf(session_id)
          return StreamingResponse(content, media_type="application/pdf")
      elif format == "csv":
          content = await service.to_csv(session_id)
          return StreamingResponse(content, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
  ```

- [ ] **S6-7**: Update `app/main.py`
  - Include export router: `app.include_router(export.router)`

- [ ] **S6-8**: Create `frontend/src/components/ExportButton.jsx`
  - Dropdown menu: PDF | HTML | CSV
  - On click: `POST /api/sessions/{session_id}/export?format=X`
  - Trigger browser download with timestamp filename
  - Show loading spinner during export

- [ ] **S6-9**: Add ExportButton to navbar in `frontend/src/App.jsx`
  - Position in header next to settings
  - Only show if session is loaded

- [ ] **S6-10**: Responsive polish pass
  - Verify dashboard stacks on mobile (width < 768px)
  - Verify chat blob doesn't overlap content
  - Verify all buttons/inputs accessible on touch devices

- [ ] **S6-11**: Performance optimization pass
  - Debounce layout saves (no more than 1 request per 500ms)
  - Lazy-load chart images in export
  - Cache export results for 5 minutes

- [ ] **S6-12**: Final testing checklist
  ```
  ✓ Kill-switch: Stop button cancels request within 1s
  ✓ Multi-file: Upload 2-3 CSVs, verify merged shape
  ✓ API Keys: Update Gemini key, test call succeeds
  ✓ Dashboard: Drag, resize, delete → persist after reload
  ✓ Chat Blob: Collapse/expand, message history intact
  ✓ Export: PDF/HTML/CSV files open correctly
  ✓ Mobile: Dashboard stacks, chat collapses on < 768px
  ✓ No regression: All existing features work (upload, analyze, insights)
  ```

### Verification
```
✓ Export PDF: Opens in reader, contains all charts + data
✓ Export HTML: Opens in browser, all images load
✓ Export CSV: Opens in Excel, all sheets present and data intact
✓ Filename includes timestamp: analytics_2026-04-20_143052.pdf
✓ Export takes < 5 seconds for typical session
✓ Mobile responsive: No UI overlap, all buttons accessible
```

### Dependencies
Depends on: Sprints 1-5 (final layer, uses all previous work)

---

## Deployment Timeline

### Week 1 (Sprint 1-2)
- Mon-Tue: Sprint 1 (Kill Switch)
- Wed-Thu: Sprint 2 (Multi-file)
- Fri: Code review + staging deploy

### Week 2 (Sprint 3-4)
- Mon: Sprint 3 (API Key Management)
- Tue-Wed: Sprint 4 (Dashboard)
- Thu: Code review + staging deploy

### Week 3 (Sprint 5)
- Mon-Tue: Sprint 5 (Chat Blob)
- Wed: Code review + staging validation

### Week 4 (Sprint 6)
- Mon-Tue: Sprint 6 (Export)
- Wed-Thu: Final testing + bugfixes
- Fri: Production deploy + monitoring

---

## Architecture Decisions

| Decision | Rationale | Alternative |
|----------|-----------|-------------|
| **In-memory connection tracking** | Fastest cancellation (1s response) | DB persist (slower but durable) |
| **Concat-first multi-file merge** | 90% of use cases | Key-based join (more complex) |
| **React-Grid-Layout** | Mature, battle-tested, drag/resize built-in | Custom CSS Grid (more control but complex) |
| **Weasyprint for PDF** | Simple HTML → PDF, good chart rendering | Reportlab (more control, bigger bundle) |
| **Blob UI in corner** | Non-intrusive, always discoverable | Sidebar drawer (competes with existing nav) |

---

## Risk Register

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|-----------|
| **Kill-switch timeout** (httpx hangs after cancel) | Medium | High | Add 5-second hard timeout, force-close session |
| **Multi-file OOM** (large merged dataset) | Medium | High | Validate total file size < 500MB before merge |
| **PDF rendering failure** (complex charts) | Low | Medium | Test Plotly → PNG pipeline; fallback to HTML |
| **Chat blob overlap** (tiny mobile screens) | Low | Low | CSS media query at 360px, reposition blob |
| **Layout persistence bug** (corrupted layout JSON) | Low | Medium | Validate layout_config schema before save |

---

## Success Metrics

- ✅ Kill-switch: Request cancellation within 1 second
- ✅ Multi-file: Support up to 5 simultaneous uploads (500MB total)
- ✅ Dashboard: Drag/drop/resize with zero jank
- ✅ Chat Blob: Smooth collapse/expand animation (60 FPS)
- ✅ Export: PDF/HTML/CSV generation < 5 seconds
- ✅ Mobile: Responsive on 360px width devices
- ✅ Zero regressions: All existing features functional

---

## Files Summary

### Backend (12 modified + 6 new = 18 total)

**New Files** (6):
- `app/providers/connection_manager.py`
- `app/routers/settings.py`
- `app/models/layout.py`
- `app/routers/export.py`
- `app/services/export_service.py`
- `app/routers/dashboard.py`

**Modified Files** (12):
- `app/providers/lm_studio.py` (capture request object)
- `app/engine/chat_agent.py` (register/unregister connections)
- `app/routers/chat.py` (add cancel endpoint)
- `app/routers/upload.py` (add multi-file endpoint)
- `app/models/session.py` (extend for multi-file)
- `app/services/preprocessing.py` (add merge_dataframes)
- `app/engine/data_analyzer.py` (classify merged data)
- `app/main.py` (include new routers)
- Database migration (alter session table)

### Frontend (5 modified + 5 new = 10 total)

**New Files** (5):
- `src/components/ChatBlob.jsx`
- `src/components/ExportButton.jsx`
- `src/components/SettingsView.jsx`
- `src/lib/export.js`

**Modified Files** (5):
- `src/components/Layout.jsx` (restructure for chat)
- `src/components/ChatPanel.jsx` (add stop button + collapse)
- `src/components/DashboardView.jsx` (react-grid-layout)
- `src/components/UploadView.jsx` (multi-file support)
- `src/App.jsx` (manage state + routing)

---

## Next Steps

1. **Review this plan** with team
2. **Prioritize**: Confirm Sprint 1 starts first
3. **Setup tracking**: Assign tasks, set deadlines
4. **Create branches**: `feature/phase5-sprint-X` for each sprint
5. **Start coding**: Sprint 1 kickoff (kill-switch)

---

**Questions?** Refer to `/memories/repo/phase5_implementation.md` for detailed task breakdown.
