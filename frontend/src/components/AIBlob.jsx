import React from 'react';

export default function AIBlob({ status, isAnalyzing, embedded = false }) {
  if (embedded) {
    return (
      <div className="relative group">
        <div className={`w-12 h-12 accent-gradient flex items-center justify-center shadow-xl transition-all duration-700 ai-blob-shape ${
          isAnalyzing ? 'animate-pulse scale-110' : 'ai-blob-idle hover:scale-105'
        }`}>
          <div className="flex gap-2">
            <div className={`w-1.5 h-1.5 bg-white rounded-full ${isAnalyzing ? 'animate-bounce' : ''}`}></div>
            <div className={`w-1.5 h-1.5 bg-white rounded-full ${isAnalyzing ? 'animate-bounce [animation-delay:0.2s]' : ''}`}></div>
          </div>
          <div className="absolute bottom-3 w-3 h-0.5 bg-white/40 rounded-full"></div>
        </div>
        {isAnalyzing && (
          <div className="absolute inset-0 bg-blue-500/20 rounded-full animate-ping"></div>
        )}
      </div>
    );
  }

  return (
    <div className="fixed bottom-10 right-10 z-[60] flex flex-col items-center group">
      {/* Speech Bubble */}
      <div className={`mb-6 glass-panel p-4 rounded-3xl border border-slate-200 dark:border-white/5 transition-all duration-500 shadow-2xl max-w-[200px] bg-white dark:bg-slate-900/60 ${
        isAnalyzing || status ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-4 pointer-events-none'
      }`}>
        <p className="text-[10px] font-black text-blue-500 dark:text-blue-400 uppercase tracking-widest mb-1">Blob Assistant</p>
        <p className="text-xs text-slate-700 dark:text-white/80 font-medium leading-relaxed">
          {status || "Ready to dive into the data!"}
        </p>
        {/* Tail */}
        <div className="absolute -bottom-2 right-8 w-4 h-4 bg-white dark:bg-slate-900 rotate-45 border-r border-b border-slate-200 dark:border-white/5"></div>
      </div>

      {/* The Blob Himself */}
      <div className="relative cursor-pointer">
        <div className={`w-16 h-16 rounded-full accent-gradient flex items-center justify-center shadow-[0_0_30px_rgba(59,130,246,0.5)] transition-all duration-700 ${
          isAnalyzing ? 'animate-pulse scale-110' : 'hover:scale-105'
        }`}>
          {/* Eyes */}
          <div className="flex gap-3">
            <div className={`w-2 h-2 bg-white rounded-full ${isAnalyzing ? 'animate-bounce' : ''}`}></div>
            <div className={`w-2 h-2 bg-white rounded-full ${isAnalyzing ? 'animate-bounce [animation-delay:0.2s]' : ''}`}></div>
          </div>
          
          {/* Mouth */}
          <div className="absolute bottom-4 w-4 h-1 bg-white/40 rounded-full"></div>
        </div>
        
        {/* Ripple Effects */}
        {isAnalyzing && (
          <div className="absolute inset-0 bg-blue-500/20 rounded-full animate-ping"></div>
        )}
      </div>
    </div>
  );
}
