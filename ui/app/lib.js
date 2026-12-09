// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// Small helpers shared by the React screens.

export const T = s => window.SGI18N?.tr(String(s)) ?? String(s);

export const nf = new Intl.NumberFormat('en-US');
export const nf1 = new Intl.NumberFormat('en-US', {maximumFractionDigits: 1});
export const nf2 = new Intl.NumberFormat('en-US', {maximumFractionDigits: 2});

export const money = n => '$' + nf.format(Math.round(Number(n) || 0));
export const num = n => nf.format(Number(n) || 0);

export const sleep = ms => new Promise(r => setTimeout(r, ms));

export const clamp = (n, lo, hi) => Math.min(hi, Math.max(lo, n));

export function sentence(t) {
  const x = String(t || '');
  const letters = x.replace(/[^A-Za-z]/g, '');
  const caps = letters.replace(/[^A-Z]/g, '').length;
  if (!letters || caps / letters.length < 0.7) return x;
  const keep = new Set(['PS5', 'PS4', 'GTA', 'VI', 'UI', 'AI', 'XP', 'USB', 'GPU', 'CPU', 'FPS', 'HDR', 'DLC', 'NPC', 'VCRR', 'WAiNK']);
  const out = x.split(/(\s+)/).map(word => {
    if (!word.trim()) return word;
    const bare = word.replace(/[^A-Za-z0-9]/g, '');
    if (keep.has(bare) || (/\d/.test(bare) && bare === bare.toUpperCase() && bare.length <= 5)) return word;
    return word.toLowerCase();
  }).join('');
  return out.replace(/(^[^A-Za-z]*)([a-z])/, (m, a, b) => a + b.toUpperCase())
    .replace(/\bwaink\b/gi, 'WAiNK')
    .replace(/\bkenton\b/gi, 'Kenton');
}

export const WHO = {lucia: 'Lucia', jason: 'Jason'};
export const whoOfInv = inv => (Number(inv) === 1 ? 'Jason' : 'Lucia');

export function when(iso) {
  if (!iso) return '';
  const d = new Date(iso);
  if (Number.isNaN(+d)) return '';
  try {
    return d.toLocaleString(document.documentElement.lang || undefined, {dateStyle: 'medium', timeStyle: 'short'});
  } catch {
    return d.toLocaleString();
  }
}

export function bytes(n) {
  const v = Number(n) || 0;
  if (v >= 1024 * 1024) return nf1.format(v / (1024 * 1024)) + ' MB';
  if (v >= 1024) return nf1.format(v / 1024) + ' KB';
  return nf.format(v) + ' B';
}

export const RISK = {
  tested: 'Tested on PS5',
  caution: 'Not tested yet',
  danger: 'Can break your save',
  experimental: 'Experimental',
  untested: 'Not tested yet',
  reported: 'Reported working',
};

export const riskText = r => RISK[r] || (r ? String(r) : '');
export const riskTone = r => (r === 'tested' || r === 'caution' ? r : 'warn');

export const SLOT_LABEL = file => {
  if (!file) return '';
  if (/sce_sdmemory/i.test(file)) return 'Autosave';
  const m = /(\d{4})$/.exec(file);
  return m ? 'Manual save ' + Number(m[1]) : file;
};

export function partLabel(x) {
  const letters = String(x || '').replace(/[^A-Za-z]/g, '');
  return letters ? sentence(String(x).replace(/_/g, ' ')) : String(x || '');
}

export function fieldValue(e) {
  return e?.newValue;
}
