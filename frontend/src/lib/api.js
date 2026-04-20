const rawBase = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
const API_BASE = rawBase.replace(/\/+$/, '');

export function apiUrl(path) {
  if (!path) return API_BASE;
  if (/^https?:\/\//i.test(path)) return path;
  const normalizedPath = path.startsWith('/') ? path : `/${path}`;
  return `${API_BASE}${normalizedPath}`;
}
