// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// The 3D preview of a wardrobe item, shown in the page's right-hand detail pane: the game's model from the 3D assets
// (viewer3d.js, three.js), with the Simple / Normal / High quality the rest of the app remembers.
import { useEffect, useRef, useState } from './html.js';
import { html } from './html.js';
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

const LEVELS = [['simple', 'Simple'], ['web', 'Normal'], ['hd', 'High']];

export function Detail3D({model}) {
  const {who, item, base} = model;
  const host = useRef(null);
  const [quality, setQuality] = useState(() => window.SGQuality3D?.current?.() || 'web');
  const [state, setState] = useState('loading');
  const [error, setError] = useState('');

  useEffect(() => {
    let dead = false, viewer = null;
    setState('loading'); setError('');
    (async () => {
      await new Promise(r => setTimeout(r, 140));      // sweeping the list: only the row the pointer rests on loads
      if (dead) return;
      const manifest = await loadManifest(base);
      // garments_by_item holds indexes into garments, for every variant of the item. A catalogue item can be listed for
      // the other character in the assets (the same garment, exported once): take it from there too.
      const other = who === 'jason' ? 'lucia' : 'jason';
      const list = [...(manifest?.garments_by_item?.[`${who}:${item.id}`] || []),
                    ...(manifest?.garments_by_item?.[`${other}:${item.id}`] || [])]
        .map(i => manifest?.garments?.[i]).filter(Boolean);
      // the exact variant: its internal name says the style and colour
      const entry = list.find(g => typeof g.source === 'string' && item.n && g.source.includes(item.n)) || list[0];
      const file = (quality === 'hd' && (entry?.hd?.file || entry?.file_hd)) || entry?.file;
      if (!entry || !file) { if (!dead) setState('none'); return; }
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
      try { host.current?.replaceChildren(); } catch { /* the pane is gone */ }
    };
  }, [who, item.id, item.n, quality, base]);

  const choose = q => { try { window.SGQuality3D?.choose?.(q); } catch { /* a page without the setting */ } setQuality(q); };

  return html`<div className="sg-detail-3d">
    <div className="sg3d-stage" ref=${host} data-state=${state}>
      ${state === 'loading' ? html`<p className="sg3d-note">${T('Loading the 3D model\u2026')}</p>` : null}
      ${state === 'none' ? html`<p className="sg3d-note">${T('No 3D model for this item yet.')}</p>` : null}
      ${state === 'error' ? html`<p className="sg3d-note">${T('The 3D model could not be loaded.')}</p>` : null}
    </div>
    <div className="sg3d-foot">
      <label className="sg3d-quality"><span>${T('3D quality')}</span>
        <select value=${quality} onChange=${e => choose(e.currentTarget.value)}>
          ${LEVELS.map(([v, label]) => html`<option key=${v} value=${v}>${T(label)}</option>`)}
        </select>
      </label>
    </div>
  </div>`;
}
