import React, { useState, useEffect } from 'react';
import Layout from './components/Layout';
import UploadView from './components/UploadView';
import DashboardView from './components/DashboardView';
import NotebookView from './components/NotebookView';
import ChatPanel from './components/ChatPanel';
import SettingsView from './components/SettingsView';
import { apiUrl } from './lib/api';

export default function App() {
  const [currentSession, setCurrentSession] = useState(null);
  const [activeTab, setActiveTab] = useState('dashboard');
  const [dashboardRefreshKey, setDashboardRefreshKey] = useState(0);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisStatus, setAnalysisStatus] = useState('Initializing...');
  const [selectedModel, setSelectedModel] = useState('local');
  const [theme, setTheme] = useState('dark');
  const [language, setLanguage] = useState('EN');

  // Apply dark class to HTML root for Tailwind dark mode
  useEffect(() => {
    if (theme === 'dark') {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
  }, [theme]);

  const handleUploadComplete = async (session) => {
    setCurrentSession(session);
    setIsAnalyzing(true);
    setAnalysisStatus('Starting analysis pipeline...');

    try {
      const response = await fetch(
        apiUrl(`/api/sessions/${session.session_id}/analyze?provider=${selectedModel}`),
        { method: 'POST' }
      );
      if (!response.ok) throw new Error('Analysis failed');

      const reader = response.body.getReader();
      const decoder = new TextDecoder();

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        const chunk = decoder.decode(value);
        for (const line of chunk.split('\n')) {
          if (line.startsWith('data: ')) {
            try {
              const data = JSON.parse(line.slice(6));
              if (data.message) setAnalysisStatus(data.message);
              if (data.insights_count) setAnalysisStatus(`✓ ${data.insights_count} insights generated`);
            } catch {
              // Ignore keep-alive and partial SSE lines that are not valid JSON.
            }
          }
        }
      }

      setIsAnalyzing(false);
      setActiveTab('dashboard');
    } catch (e) {
      console.error(e);
      setAnalysisStatus('Analysis failed. Please try again.');
      setIsAnalyzing(false);
    }
  };

  const handleSessionSelect = (session) => {
    setCurrentSession({ session_id: session.id, ...session });
    setActiveTab('dashboard');
  };

  const handleNewSession = () => {
    setCurrentSession(null);
    setActiveTab('dashboard');
  };

  const renderContent = () => {
    if (!currentSession) {
      return <UploadView onUploadComplete={handleUploadComplete} isAnalyzing={isAnalyzing} status={analysisStatus} />;
    }

    if (isAnalyzing) {
      return (
        <div className="flex flex-col items-center justify-center h-full gap-8">
          <div className="relative">
            <div className="w-20 h-20 border-4 border-blue-500/10 rounded-full" />
            <div className="absolute inset-0 border-4 border-blue-500 border-t-transparent rounded-full animate-spin shadow-[0_0_20px_rgba(59,130,246,0.3)]" />
          </div>
          <div className="text-center space-y-2">
            <h2 className="text-2xl font-black text-slate-900 dark:text-white tracking-tight">{analysisStatus}</h2>
            <p className="text-slate-500 font-bold uppercase tracking-widest text-[10px] animate-pulse">Building insights & notebook cells...</p>
          </div>
        </div>
      );
    }

    switch (activeTab) {
      case 'dashboard':
        return <DashboardView sessionId={currentSession.session_id} theme={theme} refreshKey={dashboardRefreshKey} />;
      case 'notebook':
        return <NotebookView sessionId={currentSession.session_id} theme={theme} />;
      case 'settings':
        return <SettingsView />;
      default:
        return <DashboardView sessionId={currentSession.session_id} theme={theme} />;
    }
  };

  return (
    <Layout
      activeTab={activeTab}
      setActiveTab={setActiveTab}
      sessionId={currentSession?.session_id}
      selectedModel={selectedModel}
      setSelectedModel={setSelectedModel}
      theme={theme}
      setTheme={setTheme}
      language={language}
      setLanguage={setLanguage}
      isAnalyzing={isAnalyzing}
      analysisStatus={analysisStatus}
      onSessionSelect={handleSessionSelect}
      onNewSession={handleNewSession}
      chatPanel={
        <ChatPanel
          sessionId={currentSession?.session_id}
          selectedModel={selectedModel}
          theme={theme}
          onInsightGenerated={(payload) => {
            setDashboardRefreshKey(prev => prev + 1);
            if (payload?.hasChart) {
              setActiveTab('dashboard');
            }
          }}
        />
      }
    >
      {renderContent()}
    </Layout>
  );
}
