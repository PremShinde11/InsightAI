import React, { useEffect, useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import Plot from './PlotWrapper';
import { apiUrl } from '../lib/api';

export default function NotebookView({ sessionId }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let cancelled = false;

    fetch(apiUrl(`/api/notebook/${sessionId}`))
      .then(res => {
        if (!res.ok) throw new Error('Failed to load notebook');
        return res.json();
      })
      .then(d => {
        if (cancelled) return;
        setData(d);
        setLoading(false);
      })
      .catch((e) => {
        if (cancelled) return;
        setError(e.message || 'Failed to load notebook');
        setLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, [sessionId]);

  if (loading) return (
    <div className="max-w-5xl mx-auto space-y-8">
      {[1, 2, 3, 4].map(i => <div key={i} className="h-32 glass-panel animate-pulse rounded-3xl"></div>)}
    </div>
  );

  if (error) {
    return (
      <div className="max-w-5xl mx-auto">
        <div className="glass-panel rounded-3xl p-8 border border-rose-300/40 bg-rose-50/60 dark:bg-rose-500/10">
          <h3 className="text-lg font-black text-rose-700 dark:text-rose-300">Notebook Unavailable</h3>
          <p className="text-sm text-slate-600 dark:text-slate-300 mt-2">{error}</p>
        </div>
      </div>
    );
  }

  const cells = data?.cells || [];

  return (
    <div className="max-w-5xl mx-auto space-y-10 sm:space-y-12 pb-24 sm:pb-32">
      <header className="flex items-center justify-between mb-10 sm:mb-16 border-b border-slate-200 dark:border-white/5 pb-6 sm:pb-8">
        <div className="flex items-center gap-4">
          <div className="w-10 h-10 rounded-xl bg-orange-500/20 flex items-center justify-center text-orange-500 text-xl">📓</div>
          <div>
            <h2 className="text-2xl font-black text-slate-900 dark:text-white tracking-tighter">Analysis Notebook</h2>
            <p className="text-slate-500 text-xs font-bold uppercase tracking-widest mt-1">Audit trail & execution flow</p>
          </div>
        </div>
      </header>

      {cells.length === 0 && (
        <div className="glass-panel rounded-[2rem] p-10 border border-slate-200 dark:border-white/5 text-center">
          <h3 className="text-xl font-black text-slate-900 dark:text-white">No Notebook Cells Yet</h3>
          <p className="text-slate-500 mt-2">Run analysis or ask a chart/code question in chat to populate notebook outputs.</p>
        </div>
      )}

      <div className="space-y-10">
        {cells.map(cell => (
          <div key={cell.id} className="relative group">
            <div className="hidden xl:block absolute -left-16 top-4 w-10 text-right text-[10px] font-black text-slate-400 dark:text-slate-700 opacity-40 group-hover:opacity-100 transition-opacity font-mono">
              IN [{cell.execution_order}]
            </div>
            
            <div className="glass-panel rounded-[2rem] overflow-hidden border border-slate-200 dark:border-white/5 shadow-xl dark:shadow-2xl bg-white/50 dark:bg-slate-900/60">
              {cell.cell_type === 'markdown' && (
                <div className="p-10 text-slate-700 dark:text-slate-300 leading-relaxed prose dark:prose-invert max-w-none">
                  <ReactMarkdown remarkPlugins={[remarkGfm]}>
                    {cell.source.replace(/^### Question:/g, '### Question:')}
                  </ReactMarkdown>
                </div>
              )}

              {cell.cell_type === 'code' && (
                <div className="flex flex-col">
                  <div className="flex items-center justify-between px-8 py-3 bg-slate-50 dark:bg-white/[0.02] border-b border-slate-200 dark:border-white/5">
                    <div className="flex items-center gap-3">
                      <div className="w-2 h-2 rounded-full bg-blue-500"></div>
                      <span className="text-[10px] font-black text-slate-500 dark:text-slate-400 uppercase tracking-widest">Python 3.10</span>
                    </div>
                    <div className="text-[10px] font-bold text-slate-400 dark:text-slate-600 uppercase tracking-widest">
                      {cell.duration_ms ? `${(cell.duration_ms / 1000).toFixed(2)}s` : 'Executed'}
                    </div>
                  </div>
                  
                  <div className="p-8 bg-slate-100 dark:bg-black/40 font-mono text-sm text-blue-600 dark:text-blue-300/90 overflow-x-auto whitespace-pre">
                    <code>{cell.source}</code>
                  </div>
                  
                  {cell.outputs && cell.outputs.length > 0 && (
                    <div className="p-8 bg-white dark:bg-white/[0.01] border-t border-slate-200 dark:border-white/5">
                      <div className="text-[10px] font-black text-slate-400 dark:text-slate-600 uppercase tracking-widest mb-6 border-b border-slate-200 dark:border-white/5 pb-2">Output</div>
                      <div className="space-y-6">
                        {cell.outputs.map((out, idx) => (
                          <div key={idx} className="text-sm font-medium text-slate-700 dark:text-slate-400">
                            {out.output_type === 'text' && (
                              <pre className="whitespace-pre-wrap font-mono text-slate-600 dark:text-slate-500 bg-slate-100 dark:bg-black/20 p-4 rounded-xl">
                                {out.data}
                              </pre>
                            )}
                            {out.output_type === 'stream' && (
                              <pre className="whitespace-pre-wrap font-mono text-slate-600 dark:text-slate-500 bg-slate-100 dark:bg-black/20 p-4 rounded-xl">
                                {typeof out.data === 'string' ? out.data : JSON.stringify(out.data, null, 2)}
                              </pre>
                            )}
                            {out.output_type === 'table' && (
                              <div className="overflow-x-auto bg-slate-50 dark:bg-black/20 rounded-2xl border border-slate-200 dark:border-white/5 p-4">
                                <TableRenderer data={out.data} />
                              </div>
                            )}
                            {out.output_type === 'chart' && (
                              <div className="bg-slate-50 dark:bg-black/20 rounded-3xl p-6 border border-slate-200 dark:border-white/5">
                                <Plot
                                  data={out.data.data}
                                  layout={{
                                    ...out.data.layout,
                                    autosize: true,
                                    height: 400,
                                    font: { family: 'Inter, sans-serif', color: '#64748b' },
                                    margin: { l: 40, r: 20, t: 10, b: 40 },
                                    paper_bgcolor: 'rgba(0,0,0,0)',
                                    plot_bgcolor: 'rgba(0,0,0,0)',
                                    xaxis: { ...out.data.layout.xaxis, gridcolor: 'rgba(100,100,100,0.1)', linecolor: 'rgba(100,100,100,0.2)' },
                                    yaxis: { ...out.data.layout.yaxis, gridcolor: 'rgba(100,100,100,0.1)', linecolor: 'rgba(100,100,100,0.2)' },
                                  }}
                                  useResizeHandler={true}
                                  className="w-full h-full"
                                  config={{ responsive: true, displayModeBar: false }}
                                />
                              </div>
                            )}
                            {out.output_type === 'error' && (
                              <pre className="whitespace-pre-wrap font-mono text-rose-600 dark:text-rose-400 bg-rose-50 dark:bg-rose-500/10 p-4 rounded-xl border border-rose-300/40">
                                {typeof out.data === 'string' ? out.data : JSON.stringify(out.data, null, 2)}
                              </pre>
                            )}
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}

              {cell.cell_type === 'chart' && (
                <div className="p-8 bg-white dark:bg-white/[0.01] border-t border-slate-200 dark:border-white/5">
                  <div className="text-[10px] font-black text-slate-400 dark:text-slate-600 uppercase tracking-widest mb-4">Chart Cell</div>
                  {cell.source && (
                    <div className="mb-4 text-sm font-medium text-slate-600 dark:text-slate-300">{cell.source}</div>
                  )}
                  <div className="space-y-6">
                    {(cell.outputs || []).map((out, idx) => (
                      <div key={idx} className="text-sm font-medium text-slate-700 dark:text-slate-400">
                        {out.output_type === 'chart' && out.data && (
                          <div className="bg-slate-50 dark:bg-black/20 rounded-3xl p-6 border border-slate-200 dark:border-white/5">
                            <Plot
                              data={out.data.data}
                              layout={{
                                ...out.data.layout,
                                autosize: true,
                                height: 400,
                                font: { family: 'Inter, sans-serif', color: '#64748b' },
                                margin: { l: 40, r: 20, t: 10, b: 40 },
                                paper_bgcolor: 'rgba(0,0,0,0)',
                                plot_bgcolor: 'rgba(0,0,0,0)',
                                xaxis: { ...out.data.layout?.xaxis, gridcolor: 'rgba(100,100,100,0.1)', linecolor: 'rgba(100,100,100,0.2)' },
                                yaxis: { ...out.data.layout?.yaxis, gridcolor: 'rgba(100,100,100,0.1)', linecolor: 'rgba(100,100,100,0.2)' },
                              }}
                              useResizeHandler
                              className="w-full h-full"
                              config={{ responsive: true, displayModeBar: false }}
                            />
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {cell.cell_type === 'error' && (
                <div className="p-8 bg-red-500/10 dark:bg-red-500/5 border-l-4 border-red-500">
                  <div className="text-[10px] font-black text-red-600 dark:text-red-500 uppercase tracking-widest mb-2">Runtime Error</div>
                  <pre className="font-mono text-red-500 dark:text-red-400 text-xs overflow-x-auto whitespace-pre-wrap">
                    {cell.outputs?.[0]?.data || cell.source}
                  </pre>
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function TableRenderer({ data }) {
  if (!data) return null;
  
  if (Array.isArray(data)) {
    if (data.length === 0) return <p>Empty dataset</p>;
    const columns = Object.keys(data[0]);
    return (
      <table className="min-w-full text-[11px] font-mono text-slate-700 dark:text-slate-400">
        <thead>
          <tr className="border-b border-slate-200 dark:border-white/5 text-slate-500 dark:text-slate-600 uppercase">
            {columns.map(c => <th key={c} className="px-3 py-2 text-left">{c}</th>)}
          </tr>
        </thead>
        <tbody>
          {data.map((row, i) => (
            <tr key={i} className="border-b border-slate-200 dark:border-white/5 hover:bg-slate-100 dark:hover:bg-white/[0.02]">
              {columns.map(c => <td key={c} className="px-3 py-2 truncate max-w-[200px]">{String(row[c])}</td>)}
            </tr>
          ))}
        </tbody>
      </table>
    );
  }

  const columns = Object.keys(data);
  const rows = Object.keys(data[columns[0]] || {});

  return (
    <table className="min-w-full text-[11px] font-mono text-slate-700 dark:text-slate-400">
      <thead>
        <tr className="border-b border-slate-200 dark:border-white/5 text-slate-500 dark:text-slate-600 uppercase">
          <th className="px-3 py-2 text-left">Stat</th>
          {columns.map(c => <th key={c} className="px-3 py-2 text-left">{c}</th>)}
        </tr>
      </thead>
      <tbody>
        {rows.map(r => (
           <tr key={r} className="border-b border-slate-200 dark:border-white/5 hover:bg-slate-100 dark:hover:bg-white/[0.02]">
             <td className="px-3 py-2 font-black text-slate-400 dark:text-slate-500 uppercase">{r}</td>
             {columns.map(c => <td key={c} className="px-3 py-2">
               {typeof data[c][r] === 'number' ? data[c][r].toLocaleString(undefined, { maximumFractionDigits: 3 }) : String(data[c][r])}
             </td>)}
           </tr>
        ))}
      </tbody>
    </table>
  );
}
