import React, { useState, useRef, useEffect } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import Plot from './PlotWrapper';
import { apiUrl } from '../lib/api';

export default function ChatPanel({ sessionId, selectedModel, theme, className = '', onInsightGenerated }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const fileInputRef = useRef(null);
  const messagesEndRef = useRef(null);
  const abortControllerRef = useRef(null);
  const isDark = theme === 'dark';

  const handleCancel = async () => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      abortControllerRef.current = null;
    }
    setIsTyping(false);
    setMessages(prev => [...prev, { role: 'system', content: 'Chat generation stopped.' }]);

    try {
      await fetch(apiUrl(`/api/chat/${sessionId}/cancel`), { method: 'POST' });
    } catch (e) {
      console.error('Cancel failed:', e);
    }
  };

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = async (overrideInput = null) => {
    const textToSend = overrideInput || input;
    if (!textToSend.trim() || isTyping) return;

    const userQuery = textToSend.trim();
    setMessages(prev => [...prev, { role: 'user', content: userQuery }]);
    if (!overrideInput) setInput('');
    setIsTyping(true);
    const controller = new AbortController();
    abortControllerRef.current = controller;

    try {
      const response = await fetch(apiUrl(`/api/chat/${sessionId}`), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: userQuery, provider: selectedModel }),
        signal: controller.signal,
      });

      if (!response.ok) throw new Error('Chat failed');
      const data = await response.json();

      // Parse sandbox results for charts
      const sandboxResult = data.sandbox_result || data.metadata?.sandbox_result;
      const chartSpec = sandboxResult?.chart_spec;
      const codeRan = data.code || data.metadata?.code;

      setMessages(prev => [...prev, {
        role: 'assistant',
        content: data.answer || '',
        chart: chartSpec || null,
        code: codeRan || null,
      }]);

      onInsightGenerated?.({
        hasChart: Boolean(chartSpec),
        hasCode: Boolean(codeRan)
      });
    } catch (e) {
      if (e?.name === 'AbortError') {
        return;
      }
      console.error(e);
      setMessages(prev => [...prev, {
        role: 'system',
        content: 'Sorry, an error occurred during analysis.'
      }]);
    } finally {
      abortControllerRef.current = null;
      setIsTyping(false);
    }
  };

  const handleFileUpload = (e) => {
    const file = e.target.files[0];
    if (!file) return;
    setMessages(prev => [...prev, { role: 'system', content: `📎 Attached: ${file.name}` }]);
  };

  if (!sessionId) {
    return (
      <div className="flex-1 flex flex-col items-center justify-center bg-slate-50 dark:bg-slate-900 border-r border-slate-200 dark:border-white/5">
        <div className="text-5xl mb-4 opacity-30">💬</div>
        <p className="text-slate-400 dark:text-slate-500 text-xs font-black uppercase tracking-widest">Upload data to start chatting</p>
      </div>
    );
  }

  return (
    <div className={`flex flex-col h-full bg-slate-50 dark:bg-slate-900/40 border-r border-slate-200 dark:border-white/5 w-full min-w-0 xl:w-[420px] xl:min-w-[340px] xl:max-w-[46vw] ${className}`}>
      {/* Header */}
      <div className="px-6 py-4 border-b border-slate-200 dark:border-white/5 flex items-center gap-3 bg-white dark:bg-slate-950/50">
        <div className="w-8 h-8 rounded-xl accent-gradient flex items-center justify-center text-white text-sm shadow-lg">💬</div>
        <div>
          <h2 className="text-sm font-black text-slate-900 dark:text-white tracking-tight">Chat & Analysis</h2>
          <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">Ask questions about your data</p>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-4 py-4 space-y-4 scrollbar-hide">
        {messages.length === 0 ? (
          <div className="h-full flex flex-col items-center justify-center gap-4 opacity-40">
            <div className="text-4xl">🔍</div>
            <p className="text-slate-500 text-xs font-black uppercase tracking-widest text-center">Ask anything about your dataset</p>
          </div>
        ) : (
          messages.map((m, i) => (
            <div key={i} className={`flex flex-col ${m.role === 'user' ? 'items-end' : 'items-start'}`}>
              {/* Role Label */}
              <span className={`text-[9px] font-black uppercase tracking-widest mb-1.5 px-1 ${
                m.role === 'user' ? 'text-blue-500' : m.role === 'system' ? 'text-slate-400' : 'text-slate-500 dark:text-slate-400'
              }`}>
                {m.role === 'assistant' ? '🤖 Analyst' : m.role === 'user' ? 'You' : 'System'}
              </span>

              {/* Bubble */}
              {m.content && (
                <div className={`max-w-full px-4 py-3 rounded-2xl text-sm leading-relaxed ${
                  m.role === 'user'
                    ? 'bg-blue-600 text-white rounded-br-sm shadow-lg shadow-blue-500/20'
                    : m.role === 'system'
                    ? 'bg-slate-200 dark:bg-white/5 text-slate-500 italic rounded-bl-sm'
                    : 'bg-white dark:bg-white/[0.06] text-slate-800 dark:text-slate-100 border border-slate-200 dark:border-white/10 rounded-bl-sm shadow-sm prose prose-sm dark:prose-invert max-w-none'
                }`}>
                  {m.role === 'assistant' ? (
                    <ReactMarkdown remarkPlugins={[remarkGfm]}>{m.content}</ReactMarkdown>
                  ) : m.content}
                </div>
              )}

              {/* Chart from sandbox */}
              {m.chart && (
                <div className="mt-3 w-full bg-white dark:bg-black/20 rounded-2xl border border-slate-200 dark:border-white/10 overflow-hidden shadow-sm">
                  <div className="px-4 py-2 border-b border-slate-100 dark:border-white/5 flex items-center gap-2">
                    <div className="w-1.5 h-1.5 rounded-full bg-blue-500"></div>
                    <span className="text-[10px] font-black text-slate-400 uppercase tracking-widest">Chart Output</span>
                  </div>
                  <div className="p-2 h-56">
                    <Plot
                      data={m.chart.data}
                      layout={{
                        ...m.chart.layout,
                        autosize: true,
                        font: { family: 'Inter, sans-serif', color: isDark ? '#94a3b8' : '#334155', size: 11 },
                        margin: { l: 36, r: 12, t: 20, b: 36 },
                        paper_bgcolor: 'rgba(0,0,0,0)',
                        plot_bgcolor: 'rgba(0,0,0,0)',
                        xaxis: { ...m.chart.layout?.xaxis, gridcolor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)', linecolor: isDark ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.1)' },
                        yaxis: { ...m.chart.layout?.yaxis, gridcolor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)', linecolor: isDark ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.1)' },
                      }}
                      useResizeHandler
                      className="w-full h-full"
                      config={{ responsive: true, displayModeBar: false }}
                    />
                  </div>
                </div>
              )}

              {/* Code snippet (collapsible) */}
              {m.code && (
                <details className="mt-2 w-full">
                  <summary className="cursor-pointer text-[10px] font-black text-slate-400 hover:text-blue-500 uppercase tracking-widest">View Code</summary>
                  <pre className="mt-1 p-3 bg-slate-100 dark:bg-black/30 rounded-xl text-[11px] text-blue-600 dark:text-blue-300 overflow-x-auto font-mono whitespace-pre-wrap">
                    {m.code}
                  </pre>
                </details>
              )}
            </div>
          ))
        )}

        {isTyping && (
          <div className="flex items-center gap-2 py-2 px-2">
            <div className="w-6 h-6 rounded-full accent-gradient flex items-center justify-center text-white text-xs">🤖</div>
            <div className="flex gap-1.5 items-center bg-white dark:bg-white/5 border border-slate-200 dark:border-white/10 px-4 py-3 rounded-2xl rounded-bl-sm shadow-sm">
              <div className="w-1.5 h-1.5 rounded-full bg-blue-500 animate-bounce"></div>
              <div className="w-1.5 h-1.5 rounded-full bg-blue-500 animate-bounce [animation-delay:0.15s]"></div>
              <div className="w-1.5 h-1.5 rounded-full bg-blue-500 animate-bounce [animation-delay:0.3s]"></div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Quick Actions */}
      <div className="px-4 pt-3 pb-1 flex items-center gap-2 overflow-x-auto scrollbar-hide">
        <span className="text-[9px] font-black text-slate-400 uppercase tracking-widest shrink-0">Try:</span>
        {['Show trends', 'Summary outliers', 'Correlation analysis'].map(s => (
          <button
            key={s}
            onClick={() => handleSend(s)}
            className="text-[10px] font-bold text-slate-600 dark:text-slate-400 hover:text-blue-600 dark:hover:text-blue-400 bg-white dark:bg-white/[0.03] border border-slate-200 dark:border-white/10 px-3 py-1.5 rounded-full whitespace-nowrap transition-colors hover:border-blue-300 dark:hover:border-blue-500/30 shadow-sm"
          >
            {s}
          </button>
        ))}
      </div>

      {/* Input */}
      <div className="px-4 pb-4 pt-2">
        <input type="file" ref={fileInputRef} className="hidden" onChange={handleFileUpload} />
        <div className="relative flex items-center bg-white dark:bg-white/[0.04] border border-slate-300 dark:border-white/10 rounded-2xl px-4 py-3 focus-within:border-blue-500 focus-within:shadow-[0_0_0_3px_rgba(59,130,246,0.1)] transition-all shadow-sm">
          <input
            type="text"
            placeholder="Ask a question about your data..."
            className="flex-1 bg-transparent border-none outline-none text-sm text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 font-medium"
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleSend()}
          />
          <div className="flex items-center gap-2 ml-3">
            <button
              onClick={() => fileInputRef.current?.click()}
              className="text-slate-400 hover:text-blue-500 transition-colors p-1 rounded-lg hover:bg-slate-100 dark:hover:bg-white/5"
            >📎</button>
            {isTyping ? (
              <button
                onClick={handleCancel}
                className="px-4 py-1.5 rounded-xl bg-red-600 hover:bg-red-500 text-white font-black text-[11px] uppercase tracking-widest transition-all shadow-md shadow-red-500/20"
              >
                Stop
              </button>
            ) : (
              <button
                onClick={() => handleSend()}
                disabled={!input.trim() || isTyping}
                className="px-4 py-1.5 rounded-xl bg-blue-600 hover:bg-blue-500 disabled:opacity-40 disabled:cursor-not-allowed text-white font-black text-[11px] uppercase tracking-widest transition-all shadow-md shadow-blue-500/20"
              >
                Send
              </button>
            )}
          </div>
        </div>
        {/* Status bar */}
        <div className="mt-2 flex items-center gap-2 px-1">
          <div className={`w-1.5 h-1.5 rounded-full ${sessionId ? 'bg-emerald-500' : 'bg-slate-300'}`}></div>
          <span className="text-[9px] font-black text-slate-400 uppercase tracking-widest">
            {sessionId ? 'Data loaded · Ready' : 'No data'}
          </span>
        </div>
      </div>
    </div>
  );
}
