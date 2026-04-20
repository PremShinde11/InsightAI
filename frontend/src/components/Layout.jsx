import React, { useEffect, useState } from 'react';
import Sidebar from './Sidebar';
import ChatBlob from './ChatBlob';

export default function Layout({
  children,
  chatPanel,
  activeTab,
  setActiveTab,
  sessionId,
  selectedModel,
  setSelectedModel,
  theme,
  setTheme,
  language,
  setLanguage,
  isAnalyzing,
  analysisStatus,
  onSessionSelect,
  onNewSession
}) {
  const [isMobile, setIsMobile] = useState(window.innerWidth < 1200);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [chatCollapsed, setChatCollapsed] = useState(false);
  const [unreadCount] = useState(0);

  useEffect(() => {
    const onResize = () => {
      setIsMobile(window.innerWidth < 1200);
    };
    window.addEventListener('resize', onResize);
    return () => window.removeEventListener('resize', onResize);
  }, []);

  const closeSidebar = () => setSidebarOpen(false);

  return (
    <div className={`flex h-screen overflow-hidden transition-colors duration-500 bg-slate-100 text-slate-900 dark:bg-slate-950 dark:text-slate-100`}>
      {isMobile && sidebarOpen && (
        <button
          type="button"
          className="fixed inset-0 bg-slate-950/55 backdrop-blur-sm z-30"
          onClick={closeSidebar}
        />
      )}

      {/* Sidebar */}
      <div className={isMobile
        ? `fixed inset-y-0 left-0 z-40 transition-transform duration-300 ${sidebarOpen ? 'translate-x-0' : '-translate-x-full'}`
        : 'relative z-20'}
      >
        <Sidebar
          activeTab={activeTab}
          setActiveTab={setActiveTab}
          selectedModel={selectedModel}
          setSelectedModel={setSelectedModel}
          theme={theme}
          setTheme={setTheme}
          language={language}
          setLanguage={setLanguage}
          isAnalyzing={isAnalyzing}
          analysisStatus={analysisStatus}
          onSessionSelect={onSessionSelect}
          sessionId={sessionId}
          onNavigate={closeSidebar}
          onNewSession={onNewSession}
          className={isMobile ? 'w-[84vw] max-w-[320px] h-full shadow-2xl' : ''}
        />
      </div>

      {/* Main Content */}
      <div className="flex-1 flex flex-col relative min-w-0 overflow-hidden">
        {theme === 'dark' && (
          <>
            <div className="absolute top-0 right-0 w-[500px] h-[500px] bg-blue-600/5 blur-[120px] rounded-full -z-10 pointer-events-none ambient-blob ambient-blob-top-right" />
            <div className="absolute bottom-0 left-0 w-[400px] h-[400px] bg-violet-600/5 blur-[100px] rounded-full -z-10 pointer-events-none" />
          </>
        )}

        {isMobile && (
          <div className="sticky top-0 z-20 bg-slate-100/90 dark:bg-slate-950/90 backdrop-blur border-b border-slate-200 dark:border-white/5 px-4 py-3 flex items-center gap-2">
            <button onClick={() => setSidebarOpen(true)} className="px-3 py-2 rounded-xl text-[11px] font-black uppercase tracking-widest bg-white dark:bg-white/5 border border-slate-200 dark:border-white/10">Menu</button>
            <p className="text-[10px] font-black uppercase tracking-widest text-slate-500 ml-auto">{sessionId ? `Session ${String(sessionId).slice(0, 8)}` : 'No session'}</p>
          </div>
        )}

        <main className="flex-1 overflow-y-auto p-4 sm:p-6 lg:p-10 scrollbar-hide">
          <div className="max-w-5xl mx-auto">{children}</div>
        </main>
      </div>

      {/* Chat Panel - Right Side (Desktop) or Collapsed (Mobile) */}
      {!isMobile ? (
        <div className={`flex flex-col h-screen transition-all duration-300 border-l border-slate-200 dark:border-white/5 ${chatCollapsed ? 'w-0' : 'w-[420px]'} overflow-hidden`}>
          {chatPanel}
          <button
            onClick={() => setChatCollapsed(!chatCollapsed)}
            className="absolute top-4 -left-8 px-2 py-2 rounded-lg bg-white dark:bg-white/5 border border-slate-200 dark:border-white/10 text-slate-600 dark:text-slate-400 hover:bg-blue-50 dark:hover:bg-blue-500/10 z-10"
            title="Collapse chat"
          >
            {chatCollapsed ? '◀' : '▶'}
          </button>
        </div>
      ) : (
        <>
          {/* Mobile: Chat Blob */}
          {chatCollapsed && (
            <ChatBlob onExpand={() => setChatCollapsed(false)} unreadCount={unreadCount} />
          )}
          {/* Mobile: Full-width chat overlay */}
          {!chatCollapsed && (
            <div className="fixed inset-0 bg-slate-950/55 backdrop-blur-sm z-40 flex flex-col">
              <div className="flex-1 flex flex-col bg-white dark:bg-slate-900 m-4 rounded-2xl overflow-hidden">
                <button
                  onClick={() => setChatCollapsed(true)}
                  className="absolute top-6 right-6 text-2xl z-50"
                >
                  ✕
                </button>
                {chatPanel}
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
}
