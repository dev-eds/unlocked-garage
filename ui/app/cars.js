// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// The Garage's car pictures and 3D models, from the 3D assets: carpics/<set>/<key>-320.webp for the pictures, and
// garage3d.js's readGarage + assemble for the showroom.
import { useEffect, useState } from './html.js';

const garages = new Map();                   // one promise per assets base
export function loadGarage(base) {
  if (!garages.has(base)) {
    garages.set(base, (async () => {
      try {
        const m = await (await fetch(new URL('manifest.json', base).href,
          {credentials: 'omit', referrerPolicy: 'no-referrer', mode: 'cors', cache: 'no-cache'})).json();
        const g3 = await import('../garage3d.js');
        return {garage: g3.readGarage(m, base) || {}, g3};
      } catch {
        return {garage: {}, g3: null};
      }
    })());
  }
  return garages.get(base);
}

const mapKeys = o => Object.fromEntries(Object.entries(o && typeof o === 'object' ? o : {})
  .filter(([k, v]) => /^[0-9a-z:]{1,40}$/.test(k) && typeof v === 'string' && /^[A-Za-z0-9_:/.-]{1,80}$/.test(v)));

export function useCarpics() {
  const [carpics, setCarpics] = useState({base: '', dir: '', models: {}, police: {}});
  useEffect(() => {
    let dead = false;
    (async () => {
      try {
        const m = await (await fetch('/api/models3d', {cache: 'no-store'})).json();
        const base = m?.assets?.base;
        if (!base || dead) return;
        const j = await (await fetch(new URL('carpics/manifest.json', base).href,
          {credentials: 'omit', referrerPolicy: 'no-referrer', mode: 'cors', cache: 'no-cache'})).json();
        if (dead || j?.format !== 'save-garage-carpics/1' || !/^v\d{1,3}$/.test(j.set || '')) return;
        setCarpics({base, dir: new URL(`carpics/${j.set}/`, base).href, models: mapKeys(j.models), police: mapKeys(j.police)});
      } catch { /* no pictures: the rows keep their names */ }
    })();
    return () => { dead = true; };
  }, []);
  return carpics;
}
