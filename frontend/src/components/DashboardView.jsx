import React, { useEffect, useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import Plot from './PlotWrapper';
import { apiUrl } from '../lib/api';

export default function DashboardView({ sessionId, theme, refreshKey = 0 }) {
  const [insights, setInsights] = useState([]);
  const [loading, setLoading] = useState(true);
  
  const isDark = theme === 'dark';
  const chartFontColor = isDark ? '#94a3b8' : '#334155';
  const gridColor = isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)';
  const axisColor = isDark ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.1)';

  useEffect(() => {
    let cancelled = false;

    const load = async () => {
      try {
        const dashboardRes = await fetch(apiUrl(`/api/dashboard/${sessionId}`));

        const dashboardData = await dashboardRes.json();

        if (cancelled) return;

        const nextInsights = dashboardData?.insights || [];
        setInsights(nextInsights);
        setLoading(false);
      } catch {
        if (!cancelled) setLoading(false);
      }
    };

    load();
    return () => {
      cancelled = true;
    };
  }, [sessionId, refreshKey]);

  if (loading) return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
      <div className="lg:col-span-2 h-48 glass-panel animate-pulse rounded-3xl"></div>
      <div className="h-96 glass-panel animate-pulse rounded-3xl"></div>
      <div className="h-96 glass-panel animate-pulse rounded-3xl"></div>
    </div>
  );

  const handleDeleteInsight = async (insightId) => {
    try {
      const res = await fetch(apiUrl(`/api/insights/${insightId}`), { method: 'DELETE' });
      if (!res.ok) throw new Error('Failed to delete insight');

      const nextInsights = insights.filter((item) => item.id !== insightId);
      setInsights(nextInsights);
    } catch (err) {
      console.error(err);
    }
  };

  const summaries = insights.filter((item) => item.type !== 'chart');
  const charts = insights.filter((item) => item.type === 'chart' && item.chart_spec);

  return (
    <div className="space-y-10 pb-20">
      <header className="mb-12">
        <h1 className="text-4xl font-black text-slate-900 dark:text-white tracking-tighter mb-2">Executive Summary</h1>
        <div className="h-1 w-20 accent-gradient rounded-full"></div>
      </header>

      {summaries.map((insight) => (
        <div key={insight.id} className="glass-panel rounded-[2rem] p-8 border border-slate-200 dark:border-white/5 bg-white/60 dark:bg-slate-900/60">
          <div className="flex items-start justify-between gap-3 mb-4">
            <h3 className="text-lg font-black text-slate-900 dark:text-white tracking-tight">
              {insight.title || 'Insight'}
            </h3>
            <button
              onClick={() => handleDeleteInsight(insight.id)}
              className="px-2.5 py-1 rounded-lg text-[10px] font-black uppercase tracking-widest bg-rose-600 hover:bg-rose-500 text-white"
            >
              Delete
            </button>
          </div>
          <div className="text-slate-700 dark:text-slate-300 text-sm leading-relaxed prose dark:prose-invert">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>
              {insight.description || 'No description available.'}
            </ReactMarkdown>
          </div>
        </div>
      ))}

      <div className="space-y-8">
        {charts.map((insight) => (
          <div key={insight.id} className="glass-panel rounded-[2rem] p-8 border border-slate-200 dark:border-white/5 bg-white/60 dark:bg-slate-900/60">
            <div className="flex items-start justify-between gap-3 mb-4">
              <h3 className="text-lg font-black text-slate-900 dark:text-white tracking-tight">
                {insight.title || 'Chart'}
              </h3>
              <button
                onClick={() => handleDeleteInsight(insight.id)}
                className="px-2.5 py-1 rounded-lg text-[10px] font-black uppercase tracking-widest bg-rose-600 hover:bg-rose-500 text-white"
              >
                Delete
              </button>
            </div>

            <div className="bg-slate-50 dark:bg-black/20 rounded-3xl p-6 border border-slate-200 dark:border-white/5">
              <Plot
                data={insight.chart_spec.data}
                layout={{
                  ...insight.chart_spec.layout,
                  autosize: true,
                  height: 400,
                  font: { family: 'Inter, sans-serif', color: chartFontColor },
                  margin: { l: 40, r: 20, t: 10, b: 40 },
                  paper_bgcolor: 'rgba(0,0,0,0)',
                  plot_bgcolor: 'rgba(0,0,0,0)',
                  xaxis: { ...insight.chart_spec.layout?.xaxis, gridcolor: gridColor, linecolor: axisColor },
                  yaxis: { ...insight.chart_spec.layout?.yaxis, gridcolor: gridColor, linecolor: axisColor },
                }}
                useResizeHandler
                className="w-full h-full"
                config={{ responsive: true, displayModeBar: false }}
              />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
