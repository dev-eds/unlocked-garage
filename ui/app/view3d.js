// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// The 3D preview of a wardrobe item, shown in the page's right-hand detail pane: the game's model from the 3D assets
// (viewer3d.js, three.js). The quality control lives in the pane, below the item's title.
import { useEffect, useRef, useState } from './html.js';
import { html } from './html.js';
import { T } from './lib.js';
import { loadGarage } from './cars.js';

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

export function QualitySelect({quality, onChange}) {
  return html`<label className="sg3d-quality"><span>${T('3D quality')}</span>
    <select value=${quality} onChange=${e => onChange(e.currentTarget.value)}>
      ${LEVELS.map(([v, label]) => html`<option key=${v} value=${v}>${T(label)}</option>`)}
    </select>
  </label>`;
}

export function Detail3D({model, quality = 'web', worn = false}) {
  const {who, item, base} = model;
  const host = useRef(null);
  const [state, setState] = useState('loading');

  useEffect(() => {
    let dead = false, viewer = null;
    setState('loading');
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
      const C = manifest?.characters?.[who];
      if (worn && C?.base?.file) {
        // the piece on the character, the rest of her or him bare (the old lightbox's "On Lucia" / "On Jason")
        await viewer.loadBase({url: new URL(C.base.file, base).href, meshopt: true}, {meshLayers: C.base.mesh_layers || {}});
        if (C.hair?.file && entry.slot !== 'hair') {
          await viewer.setSlot('base-hair', {url: new URL(C.hair.file, base).href, meshopt: true}, {defer: true});
        }
        await viewer.setSlot('piece', {url: new URL(file, base).href, meshopt: true},
          {layer: entry.layer, hides: entry.hides, tint: entry.colours_baked ? null : entry.preset_rgb, defer: true});
        viewer.cull(); viewer.frame(); viewer.highlight(null);
      } else {
        await viewer.show({url: new URL(file, base).href, meshopt: true});
      }
      if (dead) { try { viewer.dispose(); } catch { /* already gone */ } return; }
      setState('ready');
    })().catch(() => {
      if (!dead) setState('error');
    });
    return () => {
      dead = true;
      try { viewer?.dispose(); } catch { /* nothing drawn */ }
      // only the canvas the viewer added: the note paragraphs are React's, and removing those breaks its own updates
      try { host.current?.querySelectorAll('canvas').forEach(c => c.remove()); } catch { /* the pane is gone */ }
    };
  }, [who, item.id, item.n, quality, base, worn]);

  return html`<div className="sg-detail-3d">
    <div className="sg3d-stage" ref=${host} data-state=${state}>
      ${state === 'loading' ? html`<p className="sg3d-note">${T('Loading the 3D model\u2026')}</p>` : null}
      ${state === 'none' ? html`<p className="sg3d-note">${T('No 3D model for this item yet.')}</p>` : null}
      ${state === 'error' ? html`<p className="sg3d-note">${T('The 3D model could not be loaded.')}</p>` : null}
    </div>
  </div>`;
}

export function DetailCar3D({model, quality = 'web'}) {
  const host = useRef(null);
  const [state, setState] = useState('loading');

  useEffect(() => {
    let dead = false, viewer = null;
    setState('loading');
    (async () => {
      await new Promise(r => setTimeout(r, 140));      // sweeping the list: only the row the pointer rests on loads
      if (dead) return;
      const {garage, g3} = await loadGarage(model.base);
      const entry = garage?.[model.model];
      const n = entry ? Object.keys(entry.configs || {})[0] : null;
      const assembly = entry && n != null && g3 ? g3.assemble(entry, n, quality === 'hd' ? 'hd' : 'web') : null;
      if (!assembly) { if (!dead) setState('none'); return; }
      const mod = await import('../viewer3d.js');
      if (dead || !host.current) return;
      viewer = new mod.Showroom(host.current, {quality});
      await viewer.loadAssembly(assembly);
      if (dead) { try { viewer.dispose(); } catch { /* already gone */ } return; }
      setState('ready');
    })().catch(() => { if (!dead) setState('error'); });
    return () => {
      dead = true;
      try { viewer?.dispose(); } catch { /* nothing drawn */ }
      try { host.current?.querySelectorAll('canvas').forEach(c => c.remove()); } catch { /* the pane is gone */ }
    };
  }, [model.model, quality, model.base]);

  return html`<div className="sg-detail-3d">
    <div className="sg3d-stage" ref=${host} data-state=${state}>
      ${state === 'loading' ? html`<p className="sg3d-note">${T('Loading the 3D model\u2026')}</p>` : null}
      ${state === 'none' ? html`<p className="sg3d-note">${T('No 3D model for this car yet.')}</p>` : null}
      ${state === 'error' ? html`<p className="sg3d-note">${T('The 3D model could not be loaded.')}</p>` : null}
    </div>
  </div>`;
}
