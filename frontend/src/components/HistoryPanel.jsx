import React, { useEffect, useState } from 'react';

export default function HistoryPanel({ onSelect, selectedId }) {
  const [sessions, setSessions] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch('http://localhost:8000/api/sessions')
      .then(res => res.json())
      .then(data => {
        setSessions(data.sessions || []);
        setLoading(false);
      });
  }, []);

  return (
    <div className="w-80 h-full border-r border-slate-200 dark:border-white/5 flex flex-col bg-slate-100/50 dark:bg-black/20 overflow-hidden">
      <div className="p-6 border-b border-slate-200 dark:border-white/5">
        <h2 className="text-xl font-black text-slate-900 dark:text-white mb-1">Studio</h2>
        <p className="text-[10px] font-black text-slate-500 uppercase tracking-widest">Conversation History</p>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-2 scrollbar-hide">
        <div className="text-[10px] font-black text-slate-400 dark:text-slate-500 uppercase tracking-widest mb-4 px-2">Recent Analyses</div>
        
        {loading ? (
          [1, 2, 3].map(i => (
            <div key={i} className="h-16 rounded-2xl bg-slate-200 dark:bg-white/5 animate-pulse"></div>
          ))
        ) : sessions.length === 0 ? (
          <div className="p-8 text-center text-slate-400 text-xs font-bold">No history yet.</div>
        ) : (
          sessions.map(s => (
            <button
              key={s.id}
              onClick={() => onSelect(s)}
              className={`w-full text-left p-4 rounded-2xl transition-all duration-300 group ${
                selectedId === s.id 
                  ? 'bg-blue-600 shadow-xl shadow-blue-600/20 text-white' 
                  : 'hover:bg-slate-200 dark:hover:bg-white/5 text-slate-700 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white'
              }`}
            >
              <p className="text-xs font-bold truncate mb-1">
                {s.name || s.file_path.split(/[\\/]/).pop()}
              </p>
              <div className={`text-[9px] font-black uppercase tracking-widest opacity-70 ${selectedId === s.id ? 'text-white' : 'text-slate-500'}`}>
                {new Date(s.created_at).toLocaleDateString()} • {s.row_count} rows
              </div>
            </button>
          ))
        )}
      </div>

      <div className="p-4">
        <button className="w-full py-4 rounded-3xl bg-blue-600 hover:bg-blue-500 text-white font-black text-xs uppercase tracking-widest transition-all shadow-xl shadow-blue-600/20 active:scale-95">
          Start New Analysis
        </button>
      </div>
    </div>
  );
}
