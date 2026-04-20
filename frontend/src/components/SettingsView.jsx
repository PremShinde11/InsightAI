import React, { useEffect, useState } from 'react';
import { apiUrl } from '../lib/api';

export default function SettingsView() {
  const [form, setForm] = useState({
    lm_studio_url: '',
    lm_studio_model: '',
    lm_studio_timeout: 120,
  });
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [validating, setValidating] = useState(false);
  const [message, setMessage] = useState('');
  const [validation, setValidation] = useState(null);

  const loadSettings = async () => {
    setLoading(true);
    setMessage('');
    try {
      const res = await fetch(apiUrl('/api/settings'));
      if (!res.ok) throw new Error('Failed to load settings');
      const data = await res.json();
      setForm((prev) => ({
        ...prev,
        lm_studio_url: data.lm_studio_url || '',
        lm_studio_model: data.lm_studio_model || '',
        lm_studio_timeout: data.lm_studio_timeout || 120,
      }));
    } catch (err) {
      setMessage(err.message || 'Failed to load settings');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSettings();
  }, []);

  const onChange = (key, value) => {
    setForm((prev) => ({ ...prev, [key]: value }));
  };

  const saveSettings = async () => {
    setSaving(true);
    setMessage('');
    try {
      const payload = {
        lm_studio_url: form.lm_studio_url.trim(),
        lm_studio_model: form.lm_studio_model.trim(),
        lm_studio_timeout: Number(form.lm_studio_timeout),
      };

      const res = await fetch(apiUrl('/api/settings/update'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      if (!res.ok) {
        const body = await res.json().catch(() => ({}));
        throw new Error(body.detail || 'Failed to save settings');
      }
      setMessage('Settings saved successfully.');
    } catch (err) {
      setMessage(err.message || 'Failed to save settings');
    } finally {
      setSaving(false);
    }
  };

  const validateConnections = async () => {
    setValidating(true);
    setValidation(null);
    setMessage('');
    try {
      const payload = {
        lm_studio_url: form.lm_studio_url.trim(),
        lm_studio_timeout: Number(form.lm_studio_timeout),
      };
      const res = await fetch(apiUrl('/api/settings/validate'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      if (!res.ok) throw new Error('Validation request failed');
      const data = await res.json();
      setValidation(data);
    } catch (err) {
      setMessage(err.message || 'Validation failed');
    } finally {
      setValidating(false);
    }
  };

  return (
    <div className="p-8 bg-white dark:bg-white/[0.03] rounded-3xl border border-slate-200 dark:border-white/5 shadow-sm max-w-3xl">
      <h2 className="text-2xl font-black text-slate-900 dark:text-white mb-1 uppercase tracking-wider">Settings</h2>
      <p className="text-slate-500 font-medium mb-2">Configure local LM Studio and validate connectivity.</p>
      <p className="text-[11px] uppercase tracking-widest font-black text-slate-400 mb-6">Gemini is backend-managed for now.</p>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Field label="LM Studio Base URL" value={form.lm_studio_url} onChange={(v) => onChange('lm_studio_url', v)} placeholder="http://localhost:1234/v1" />
        <Field label="LM Studio Model" value={form.lm_studio_model} onChange={(v) => onChange('lm_studio_model', v)} placeholder="google/gemma-4-e2b" />
        <Field label="LM Studio Timeout (s)" type="number" value={form.lm_studio_timeout} onChange={(v) => onChange('lm_studio_timeout', v)} />
      </div>

      <div className="mt-6 flex flex-wrap gap-3">
        <button
          onClick={loadSettings}
          disabled={loading}
          className="px-4 py-2 rounded-xl bg-slate-200 dark:bg-white/10 hover:bg-slate-300 dark:hover:bg-white/20 text-slate-900 dark:text-white font-bold text-sm"
        >
          {loading ? 'Loading...' : 'Reload'}
        </button>
        <button
          onClick={validateConnections}
          disabled={validating}
          className="px-4 py-2 rounded-xl bg-amber-500 hover:bg-amber-400 text-white font-bold text-sm"
        >
          {validating ? 'Validating...' : 'Validate Connections'}
        </button>
        <button
          onClick={saveSettings}
          disabled={saving}
          className="px-4 py-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white font-bold text-sm"
        >
          {saving ? 'Saving...' : 'Save Settings'}
        </button>
      </div>

      {message && (
        <div className="mt-4 text-sm font-medium text-slate-600 dark:text-slate-300">{message}</div>
      )}

      {validation && (
        <div className="mt-5 grid grid-cols-1 gap-3 text-sm">
          <StatusCard title="LM Studio" ok={validation?.lm_studio?.ok} error={validation?.lm_studio?.error} />
        </div>
      )}
    </div>
  );
}

function Field({ label, value, onChange, type = 'text', placeholder = '' }) {
  return (
    <label className="flex flex-col gap-1.5">
      <span className="text-[11px] uppercase tracking-widest font-black text-slate-500">{label}</span>
      <input
        type={type}
        value={value}
        placeholder={placeholder}
        onChange={(e) => onChange(e.target.value)}
        className="px-3 py-2.5 rounded-xl border border-slate-300 dark:border-white/10 bg-white dark:bg-slate-900 text-slate-900 dark:text-white"
      />
    </label>
  );
}

function StatusCard({ title, ok, error }) {
  return (
    <div className={`rounded-xl border px-4 py-3 ${ok ? 'border-emerald-400/40 bg-emerald-50 dark:bg-emerald-500/10' : 'border-rose-400/40 bg-rose-50 dark:bg-rose-500/10'}`}>
      <div className="font-black text-xs uppercase tracking-widest mb-1">{title}</div>
      <div className={`font-semibold ${ok ? 'text-emerald-700 dark:text-emerald-300' : 'text-rose-700 dark:text-rose-300'}`}>
        {ok ? 'Connected' : 'Not connected'}
      </div>
      {!ok && error && <div className="mt-1 text-xs text-slate-600 dark:text-slate-300 break-words">{error}</div>}
    </div>
  );
}
