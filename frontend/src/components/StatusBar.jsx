import React from 'react';

export default function StatusBar({ sessionId }) {
  return (
    <div className="h-10 glass-panel border-t border-white/5 flex items-center px-8 text-[10px] font-black uppercase tracking-[0.2em] text-slate-500 justify-between shrink-0 z-20">
      <div className="flex items-center gap-6">
        <div className="flex items-center gap-2 text-emerald-500/80">
          <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 shadow-[0_0_8px_#10b981]"></span>
          Local Mode
        </div>
        <div className="w-px h-3 bg-white/10"></div>
        <span className="truncate max-w-[300px] text-slate-600">
          {sessionId ? `ID: ${sessionId}` : 'Ready for Analysis'}
        </span>
      </div>
      <div className="flex items-center gap-4">
        <span>Insight API · v2.5.0</span>
      </div>
    </div>
  );
}
