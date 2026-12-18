// All network access is centralized here. UI state never accesses SQLite or Ollama directly.
const json = async (url, options = {}) => {
  const res = await fetch(url, { cache: 'no-store', ...options });
  const payload = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(typeof payload.detail === 'string' ? payload.detail : JSON.stringify(payload.detail || payload.error || `HTTP ${res.status}`));
  return payload;
};
export const SignalForgeAPI = {
  bootstrap: () => json('/api/bootstrap'),
  health: () => json('/api/health'),
  companies: cap => json('/api/companies' + (cap ? `?cap=${encodeURIComponent(cap)}` : '')),
  company: symbol => json(`/api/companies/${encodeURIComponent(symbol)}`),
  predict: (symbol, features, persist=false) => json('/api/predict',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({symbol,features,persist})}),
  challenge: symbol => json(`/api/challenges/${encodeURIComponent(symbol)}`),
  reveal: symbol => json(`/api/challenges/${encodeURIComponent(symbol)}/reveal`,{method:'POST'}),
  experiments: () => json('/api/experiments'),
  ollamaStatus: () => json('/api/ai/status'),
  ollamaAsk: payload => json('/api/ai/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)}),
};
