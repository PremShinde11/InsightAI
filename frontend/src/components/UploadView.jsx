import React, { useState, useRef } from 'react';
import { apiUrl } from '../lib/api';

export default function UploadView({ onUploadComplete }) {
  const [isHovering, setIsHovering] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState(null);
  const [selectedFiles, setSelectedFiles] = useState([]);
  const [mergeStrategy, setMergeStrategy] = useState('concat');
  const fileInputRef = useRef(null);

  const handleFilesSelected = async (files) => {
    if (!files || files.length === 0) return;
    
    setSelectedFiles(Array.from(files));
    
    // Auto-upload if single file, show preview if multiple
    if (files.length === 1) {
      await uploadFiles(Array.from(files), 'concat');
    }
  };

  const uploadFiles = async (filesToUpload, strategy = mergeStrategy) => {
    setIsUploading(true);
    setError(null);
    
    try {
      const formData = new FormData();
      
      // Add files to form data
      if (filesToUpload.length === 1) {
        formData.append('file', filesToUpload[0]);
      } else {
        filesToUpload.forEach(file => {
          formData.append('files', file);
        });
      }
      
      // Add merge strategy
      const url = filesToUpload.length === 1 
        ? apiUrl('/api/upload')
        : apiUrl(`/api/upload/multi?merge_strategy=${strategy}`);
      
      const response = await fetch(url, {
        method: 'POST',
        body: formData,
      });
      
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || `Upload failed: ${response.statusText}`);
      }
      
      const data = await response.json();
      setSelectedFiles([]);
      onUploadComplete(data);
    } catch (e) {
      console.error(e);
      setError(e.message);
    } finally {
      setIsUploading(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsHovering(false);
    
    const files = e.dataTransfer.files;
    handleFilesSelected(files);
  };

  return (
    <div className="flex flex-col items-center justify-center h-full max-w-5xl mx-auto px-6">
      <div className="text-center mb-12 animate-float">
        <h2 className="text-5xl font-black tracking-tight mb-6 text-gradient">
          Insight API
        </h2>
        <p className="text-slate-500 dark:text-slate-400 text-lg max-w-2xl mx-auto leading-relaxed">
          The brain for your data. Self-hosted, private-first, and orchestrated by advanced local intelligence.
        </p>
      </div>

      {/* Multi-file preview section */}
      {selectedFiles.length > 1 && (
        <div className="w-full max-w-3xl mb-8 p-6 rounded-2xl bg-blue-50 dark:bg-blue-950/20 border border-blue-200 dark:border-blue-800/30">
          <div className="flex items-center gap-3 mb-4">
            <span className="text-2xl">📦</span>
            <h4 className="font-bold text-slate-900 dark:text-white">Merge Preview</h4>
          </div>
          <div className="space-y-2 mb-4">
            {selectedFiles.map((file, i) => (
              <div key={i} className="flex items-center justify-between text-sm px-3 py-2 bg-white dark:bg-slate-800 rounded-lg">
                <div className="flex items-center gap-2 flex-1 min-w-0">
                  <span>📄</span>
                  <span className="text-slate-700 dark:text-slate-300 truncate">{file.name}</span>
                </div>
                <span className="text-xs text-slate-500 ml-2 shrink-0">
                  {(file.size / 1024).toFixed(1)} KB
                </span>
              </div>
            ))}
          </div>
          <div className="flex items-center gap-3 mb-4">
            <label className="text-sm font-bold text-slate-700 dark:text-slate-300">Merge Strategy:</label>
            <select 
              value={mergeStrategy}
              onChange={(e) => setMergeStrategy(e.target.value)}
              className="px-3 py-1.5 rounded-lg bg-white dark:bg-slate-800 border border-slate-300 dark:border-slate-600 text-slate-900 dark:text-white font-medium"
            >
              <option value="concat">Concatenate (stack rows)</option>
              <option value="join">Join (merge columns)</option>
            </select>
          </div>
          <div className="flex gap-3">
            <button
              onClick={() => uploadFiles(selectedFiles, mergeStrategy)}
              disabled={isUploading}
              className="flex-1 px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white font-bold transition-all"
            >
              {isUploading ? '⏳ Merging...' : `✓ Merge ${selectedFiles.length} Files`}
            </button>
            <button
              onClick={() => setSelectedFiles([])}
              disabled={isUploading}
              className="px-4 py-2 rounded-lg bg-slate-200 dark:bg-slate-700 hover:bg-slate-300 dark:hover:bg-slate-600 text-slate-900 dark:text-white font-bold transition-all"
            >
              Clear
            </button>
          </div>
        </div>
      )}

      <div 
        className={`w-full max-w-3xl glass-panel relative rounded-[2.5rem] p-1 gap-1 group transition-all duration-500 bg-white/50 dark:bg-slate-900/40 ${
          isHovering ? 'scale-[1.01] ring-2 ring-blue-500/20' : ''
        } ${isUploading ? 'opacity-70 pointer-events-none' : ''}`}
        onDragOver={(e) => { e.preventDefault(); setIsHovering(true); }}
        onDragLeave={() => setIsHovering(false)}
        onDrop={handleDrop}
      >
        <div className={`p-8 sm:p-12 lg:p-16 flex flex-col items-center justify-center rounded-[2.4rem] border-2 border-dashed transition-all duration-500 ${
          isHovering ? 'border-blue-500/50 bg-blue-500/5' : 'border-slate-300 dark:border-slate-700/50'
        }`}>
          <div className="relative mb-8">
            <div className="absolute inset-0 bg-blue-500/20 blur-3xl rounded-full scale-150 animate-pulse"></div>
            <div className="w-24 h-24 rounded-3xl bg-gradient-to-br from-blue-600 to-indigo-600 flex items-center justify-center relative border border-white/20 shadow-2xl text-4xl transform group-hover:rotate-6 transition-transform">
              {isUploading ? (
                <div className="animate-spin border-4 border-white/30 border-t-white rounded-full w-10 h-10"></div>
              ) : (
                "📁"
              )}
            </div>
          </div>
          
          <h3 className="text-2xl font-bold text-slate-900 dark:text-white mb-3 tracking-tight">
            {isUploading ? 'Classifying Dataset...' : 'Drop your dataset here'}
          </h3>
          <p className="text-slate-500 font-medium text-center max-w-md mb-10">
            Securely process CSV, JSON, Excel, or Parquet files. Data never leaves your infrastructure.
          </p>
          
          <div className="flex gap-4">
            <button 
              className="px-8 py-4 accent-gradient text-white font-bold rounded-2xl shadow-lg hover:shadow-blue-500/40 transition-all active:scale-95 flex items-center gap-2"
              onClick={() => fileInputRef.current?.click()}
              disabled={isUploading}
            >
              <span>{isUploading ? 'Processing...' : 'Choose Files'}</span>
              {!isUploading && <span>→</span>}
            </button>
          </div>
          
          <input 
            type="file" 
            className="hidden" 
            ref={fileInputRef} 
            accept=".csv,.json,.xlsx,.parquet"
            multiple
            onChange={(e) => handleFilesSelected(e.target.files)}
          />
        </div>

        {error && (
          <div className="absolute -bottom-16 w-full text-center text-red-400 font-medium">
            <span className="bg-red-500/10 border border-red-500/20 px-4 py-2 rounded-full backdrop-blur-md">
              ⚠️ {error}
            </span>
          </div>
        )}
      </div>

      <div className="mt-16 sm:mt-20 grid grid-cols-1 sm:grid-cols-3 gap-6 sm:gap-8 w-full max-w-4xl opacity-50">
        {[
          { label: "Encrypted", icon: "🔒" },
          { label: "Local AI", icon: "🤖" },
          { label: "Interactive", icon: "✨" }
        ].map(benefit => (
          <div key={benefit.label} className="flex flex-col items-center gap-2">
            <span className="text-2xl">{benefit.icon}</span>
            <span className="text-xs uppercase tracking-widest font-bold">{benefit.label}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
