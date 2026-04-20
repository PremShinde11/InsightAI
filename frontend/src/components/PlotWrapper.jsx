import React, { lazy, Suspense } from 'react';

// Lazy-load Plotly to avoid SSR/import issues and reduce initial bundle
const LazyPlot = lazy(() =>
  Promise.all([
    import('plotly.js-dist-min'),
    import('react-plotly.js/factory'),
  ]).then(([Plotly, createPlotlyComponent]) => {
    // Interop for ESM/CJS with Vite: createPlotlyComponent might be nested
    const factory = createPlotlyComponent.default?.default || createPlotlyComponent.default || createPlotlyComponent;
    const plotlyLib = Plotly.default || Plotly;
    
    if (typeof factory !== 'function') {
      throw new Error('Plotly factory initialization failed: factory is not a function');
    }

    const PlotComponent = factory(plotlyLib);
    return { default: PlotComponent };
  })
);

export default function Plot(props) {
  return (
    <Suspense fallback={
      <div className="w-full h-full flex items-center justify-center text-slate-600">
        <div className="flex flex-col items-center gap-3">
          <div className="w-8 h-8 border-2 border-blue-500/30 border-t-blue-500 rounded-full animate-spin"></div>
          <span className="text-[10px] font-black uppercase tracking-widest">Loading chart...</span>
        </div>
      </div>
    }>
      <LazyPlot {...props} />
    </Suspense>
  );
}
