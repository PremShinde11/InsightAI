import React, { useState } from 'react';
import AIBlob from './AIBlob';
import { apiUrl } from '../lib/api';

export default function Sidebar({ 
  activeTab, 
  setActiveTab, 
  selectedModel, 
  setSelectedModel,
  theme,
  setTheme,
  language,
  setLanguage,
  isAnalyzing,
  analysisStatus,
  onSessionSelect,
  sessionId,
  onNavigate,
  onNewSession,
  className = ''
}) {
  const [historyOpen, setHistoryOpen] = useState(false);
  const [sessions, setSessions] = useState([]);
  const [loadedHistory, setLoadedHistory] = useState(false);
  const [creatingSession, setCreatingSession] = useState(false);

  const toggleHistory = async () => {
    if (!loadedHistory) {
      const res = await fetch(apiUrl('/api/sessions'));
      const data = await res.json();
      setSessions(data.sessions || []);
      setLoadedHistory(true);
    }
    setHistoryOpen(prev => !prev);
  };

  const handleNewSession = async () => {
    setCreatingSession(true);
    try {
      const res = await fetch(apiUrl('/api/sessions'), { method: 'POST' });
      if (res.ok) {
        const data = await res.json();
        if (onNewSession) onNewSession(data);
        // Refresh session list
        const sessRes = await fetch(apiUrl('/api/sessions'));
        const sessData = await sessRes.json();
        setSessions(sessData.sessions || []);
      }
    } catch (err) {
      console.error('Failed to create session:', err);
    } finally {
      setCreatingSession(false);
    }
  };

  return (
    <div className={`w-64 shrink-0 flex flex-col h-full border-r border-slate-200 dark:border-white/5 bg-white dark:bg-slate-950 z-20 ${className}`}>
      {/* Logo */}
      <div className="flex items-center gap-3 px-5 py-5 border-b border-slate-100 dark:border-white/5">
        <AIBlob status={isAnalyzing ? analysisStatus : null} isAnalyzing={isAnalyzing} embedded={true} />
        <h1 className="text-xl font-black tracking-tight text-slate-900 dark:text-white">
          Insight<span className="text-blue-500">.</span>
        </h1>
      </div>

      {/* Nav */}
      <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-1 scrollbar-hide">
        <p className="text-[10px] font-black text-slate-400 uppercase tracking-[0.2em] mb-3 px-2">Workspace</p>
        <NavItem label="Dashboard" active={activeTab === 'dashboard'} icon="📊" onClick={() => { setActiveTab('dashboard'); onNavigate?.(); }} />
        <NavItem label="Notebook" active={activeTab === 'notebook'} icon="📓" onClick={() => { setActiveTab('notebook'); onNavigate?.(); }} />
        <NavItem label="Settings" active={activeTab === 'settings'} icon="⚙️" onClick={() => { setActiveTab('settings'); onNavigate?.(); }} />

        {/* New Session Button */}
        <button
          onClick={handleNewSession}
          disabled={creatingSession}
          className="w-full flex items-center justify-center gap-2 px-3 py-2.5 rounded-xl mt-2 bg-blue-600 hover:bg-blue-700 disabled:bg-slate-300 dark:bg-blue-700 dark:hover:bg-blue-600 text-white transition-all text-xs font-black uppercase tracking-wider"
        >
          <span>{creatingSession ? '⏳' : '✨'}</span>
          <span>{creatingSession ? 'Creating...' : 'New Session'}</span>
        </button>

        {/* Collapsible History */}
        <div className="mt-4">
          <button
            onClick={toggleHistory}
            className="w-full flex items-center justify-between px-3 py-2 rounded-xl text-slate-500 hover:text-slate-800 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-white/5 transition-all"
          >
            <div className="flex items-center gap-2">
              <span className="text-base">🕘</span>
              <span className="text-xs font-black uppercase tracking-widest">History</span>
            </div>
            <span className={`text-[10px] transition-transform duration-200 ${historyOpen ? 'rotate-180' : ''}`}>▼</span>
          </button>
          {historyOpen && (
            <div className="mt-1 ml-2 space-y-1 max-h-56 overflow-y-auto scrollbar-hide">
              {sessions.length === 0 ? (
                <p className="text-xs text-slate-400 px-3 py-2">No history yet</p>
              ) : sessions.map(s => (
                <button
                  key={s.id}
                  onClick={() => {
                    onSessionSelect(s);
                    onNavigate?.();
                  }}
                  className={`w-full text-left px-3 py-2 rounded-xl text-xs transition-all ${
                    sessionId === s.id
                      ? 'bg-blue-600 text-white'
                      : 'text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-white/5 hover:text-slate-900 dark:hover:text-white'
                  }`}
                >
                  <p className="font-bold truncate">{(s.name || s.file_path?.split(/[\\/]/).pop()) ?? 'Session'}</p>
                  <p className="text-[9px] opacity-60 mt-0.5">{new Date(s.created_at).toLocaleDateString()} · {s.row_count} rows</p>
                </button>
              ))}
            </div>
          )}
        </div>
      </nav>

      {/* Bottom Controls */}
      <div className="border-t border-slate-100 dark:border-white/5 px-4 py-4 space-y-4">
        {/* Provider */}
        <div>
          <p className="text-[9px] font-black text-slate-400 uppercase tracking-widest mb-2 px-1">Provider</p>
          <div className="flex flex-col gap-1 p-1.5 bg-slate-100 dark:bg-white/[0.03] rounded-2xl border border-slate-200 dark:border-white/5">
            <ModelButton label="Gemma (Local)" active={selectedModel === 'local'} onClick={() => setSelectedModel('local')} />
            <ModelButton label="Gemini (Cloud)" active={selectedModel === 'gemini'} onClick={() => setSelectedModel('gemini')} />
          </div>
        </div>

        {/* Theme + Lang */}
        <div className="flex items-center justify-between px-1">
          <button
            onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
            className="flex items-center gap-2 text-slate-500 hover:text-blue-500 transition-colors text-xs font-bold"
          >
            <span>{theme === 'dark' ? '🌙' : '☀️'}</span>
            <span className="hidden lg:inline uppercase tracking-widest text-[10px]">{theme}</span>
          </button>
          <button
            onClick={() => setLanguage(language === 'EN' ? 'ES' : 'EN')}
            className="flex items-center gap-2 text-slate-500 hover:text-blue-500 transition-colors text-xs font-bold"
          >
            <span>🌐</span>
            <span className="hidden lg:inline uppercase tracking-widest text-[10px]">{language}</span>
          </button>
        </div>
      </div>
    </div>
  );
}

function ModelButton({ label, active, onClick }) {
  return (
    <button
      onClick={onClick}
      className={`px-3 py-2.5 rounded-xl text-[11px] font-black uppercase tracking-wider flex items-center gap-2.5 transition-all ${
        active
          ? 'bg-white dark:bg-white/10 text-slate-900 dark:text-white shadow-sm'
          : 'text-slate-500 dark:text-slate-400 hover:text-slate-700 dark:hover:text-white'
      }`}
    >
      <div className={`w-1.5 h-1.5 rounded-full flex-shrink-0 ${active ? 'bg-emerald-500 shadow-[0_0_6px_#10b981]' : 'bg-slate-300 dark:bg-slate-600'}`} />
      {label}
    </button>
  );
}

function NavItem({ label, active, icon, onClick }) {
  return (
    <button
      onClick={onClick}
      className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-xl transition-all text-sm font-semibold ${
        active
          ? 'bg-blue-50 dark:bg-blue-600/15 text-blue-600 dark:text-blue-400 border border-blue-200 dark:border-blue-500/20'
          : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-white/5'
      }`}
    >
      <span className={`text-base ${active ? '' : 'opacity-60'}`}>{icon}</span>
      <span>{label}</span>
      {active && <div className="ml-auto w-1.5 h-1.5 rounded-full bg-blue-500 shadow-[0_0_8px_#3b82f6]" />}
    </button>
  );
}
