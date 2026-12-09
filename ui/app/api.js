// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// The local engine's JSON API. Same endpoints the editor has always used.

export class ApiError extends Error {
  constructor(message, code, detail, status) {
    super(message);
    this.name = 'ApiError';
    this.code = code || null;
    this.detail = detail || null;
    this.status = status || 0;
  }
}

export async function api(path, body) {
  const init = body === undefined
    ? {cache: 'no-store'}
    : {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)};
  const res = await fetch(path, init);
  const text = await res.text();
  let data = null;
  if (text) {
    try { data = JSON.parse(text); } catch { data = text; }
  }
  if (!res.ok) {
    const code = data && typeof data === 'object' ? data.error : null;
    const detail = data && typeof data === 'object' ? data.detail : null;
    throw new ApiError(detail || code || `HTTP ${res.status}`, code, detail, res.status);
  }
  return data;
}

/** POST a file or zip as raw bytes (open a save on this computer, recover a slot). */
export async function apiBytes(path, bytes, type = 'application/octet-stream') {
  const res = await fetch(path, {method: 'POST', headers: {'Content-Type': type}, body: bytes});
  const text = await res.text();
  let data = null;
  if (text) {
    try { data = JSON.parse(text); } catch { data = text; }
  }
  if (!res.ok) {
    const code = data && typeof data === 'object' ? data.error : null;
    const detail = data && typeof data === 'object' ? data.detail : null;
    throw new ApiError(detail || code || `HTTP ${res.status}`, code, detail, res.status);
  }
  return data;
}

export const getState = () => api('/api/state');
export const discover = () => api('/api/discover', {});
export const useConsole = host => api('/api/console', {host});
export const forgetConsole = () => api('/api/console/forget', {});
export const startDownload = () => api('/api/download', {});
export const keyStatus = () => api('/api/xbox/status');
export const fetchKeys = () => api('/api/xbox/keys', {fetch: true});
export const uploadKeys = bytes => apiBytes('/api/xbox/keys', bytes);
export const chooseAccount = (owner, title) => api('/api/choose-account', {owner, ...(title ? {title} : {})});
export const startUpload = all => api('/api/upload', all ? {all: true} : {});
export const cancelJob = () => api('/api/cancel', {});
export const patchSlot = body => api('/api/patch', body);
export const restoreOriginals = slot => api('/api/restore', slot ? {slot} : {});
export const openHistory = session => api('/api/open-history', {session});
export const openBackupSlot = (backup, name) => api('/api/open-backup-slot', {backup, name});
export const inspectFile = (name, bytes) => apiBytes('/api/platform/inspect?' + new URLSearchParams({name}), bytes);
export const openPlatformSave = (id, save, platform) => api('/api/platform/open', {id, save, ...(platform ? {platform} : {})});
export const openLocalSave = (name, bytes) => apiBytes('/api/local-open?' + new URLSearchParams({name}), bytes);
export const exportSave = body => api('/api/platform/export', body);
export const exportDownloadUrl = id => '/api/platform/download?id=' + encodeURIComponent(id);
