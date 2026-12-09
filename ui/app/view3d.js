// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// View in 3D for one garment, in a lightbox like the old page's: the game's model from the 3D assets (viewer3d.js,
// three.js), with the same Simple / Normal / High quality the rest of the app remembers.
import { useEffect, useRef, useState } from './html.js';
import { html } from './html.js';
import { Button } from './components.js';
import { T } from './lib.js';

const manifests = new Map();                 // one promise per assets base, kept for the session
function loadManifest(base) {
  if (!manifests.has(base)) {
    manifests.set(base, fetch(new URL('manifest.json', base).href,
      {credentials: 'omit', referrerPolicy: 'no-referrer', mode: 'cors', cache: 'no-cache'})
      .then(r => r.ok ? r.json() : null).catch(() => null));
  }
  return manifests.get(base);
}

export const GARMENT_3D_LEVELS = [['simple', 'Simple'], ['web', 'Normal'], ['hd', 'High']];

export function View3D({who, item, title, sub, base, onClose}) {
  const host = useRef(null);
  const [quality, setQuality] = useState(() => window.SGQuality3D?.current?.() || 'web');
  const [state, setState] = useState('loading');
  const [error, setError] = useState('');

  useEffect(() => {
    let dead = false, viewer = null;
    setState('loading'); setError('');
    (async () => {
      const manifest = await loadManifest(base);
      // garments_by_item holds indexes into garments, for every variant of the item
      const list = (manifest?.garments_by_item?.[`${who}:${item.id}`] || [])
        .map(i => manifest?.garments?.[i]).filter(Boolean);
      // the exact variant this row is: its internal name says the style and colour
      const entry = list.find(g => typeof g.source === 'string' && item.n && g.source.includes(item.n)) || list[0];
      const file = (quality === 'hd' && (entry?.hd?.file || entry?.file_hd)) || entry?.file;
      if (!entry || !file) throw new Error('no model');
      const mod = await import('../viewer3d.js');
      if (dead || !host.current) return;
      viewer = new mod.Viewer(host.current, {quality, spin: true});
      await viewer.show({url: new URL(file, base).href, meshopt: true});
      if (dead) { try { viewer.dispose(); } catch { /* already gone */ } return; }
      setState('ready');
    })().catch(e => {
      if (!dead) { setError(String(e?.message || e)); setState('error'); }
    });
    return () => {
      dead = true;
      try { viewer?.dispose(); } catch { /* nothing drawn */ }
      try { host.current?.replaceChildren(); } catch { /* the box is gone */ }
    };
  }, [who, item, quality, base]);

  useEffect(() => {
    const onKey = e => { if (e.key === 'Escape') onClose(); };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [onClose]);

  const choose = q => { try { window.SGQuality3D?.choose?.(q); } catch { /* a page without the setting */ } setQuality(q); };

  return html`<div className="sg3d-back" role="dialog" aria-modal="true" aria-label=${title}
      onClick=${e => { if (e.target === e.currentTarget) onClose(); }}>
    <div className="sg3d-box">
      <div className="sg3d-head">
        <div className="sg3d-title"><h2>${title}</h2>${sub ? html`<p>${sub}</p>` : null}</div>
        <${Button} variant="small" onClick=${onClose}>${T('Close')}<//>
      </div>
      <div className="sg3d-stage" ref=${host} data-state=${state}>
        ${state === 'loading' ? html`<p className="sg3d-note">${T('Loading the 3D model\u2026')}</p>` : null}
        ${state === 'error' ? html`<p className="sg3d-note">${T('The 3D model could not be loaded.')}${error ? html` <span className="sg3d-why">${error}</span>` : null}</p>` : null}
      </div>
      <div className="sg3d-foot">
        <label className="sg3d-quality"><span>${T('3D quality')}</span>
          <select value=${quality} onChange=${e => choose(e.currentTarget.value)}>
            ${GARMENT_3D_LEVELS.map(([v, label]) => html`<option key=${v} value=${v}>${T(label)}</option>`)}
          </select>
        </label>
        <span className="sg3d-src">${T('Save Garage 3D models, exported from the game files')}</span>
      </div>
    </div>
  </div>`;
}
