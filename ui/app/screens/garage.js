// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
import { Fragment, useMemo, useState } from './../html.js';
import { html } from './../html.js';
import { useStore, useResource } from './../store.js';
import { Button, Group, Loading, Row, Section, Select, TextField, Toggle } from './../components.js';
import { T, num } from './../lib.js';
import { useCarpics } from './../cars.js';

export function GarageScreen() {
  const s = useStore();
  const file = s.slot ? encodeURIComponent(s.slot) : '';
  const {data: G, loading, error} = useResource('garage', '/api/garage?file=' + file);
  const [q, setQ] = useState('');
  const [limit, setLimit] = useState(60);
  const [onlyFree, setOnlyFree] = useState(true);
  const g = s.draft.garage || {add: [], untrack: [], plates: {}};
  const free = (G?.spots || []).filter(x => x.free);
  const [spot, setSpot] = useState('');
  const carpics = useCarpics();
  const own = new Set((G?.vehicles || []).map(v => v.model));
  const added = new Set((g.add || []).map(a => a.model));
  const models = useMemo(() => {
    const words = q.trim().toLowerCase().split(/\s+/).filter(Boolean);
    return (G?.catalogue || []).filter(m => {
      if (own.has(m.model) || added.has(m.model)) return false;
      if (onlyFree && !free.length) return false;
      if (!words.length) return true;
      return words.every(w => String(m.label + ' ' + (m.class || '') + ' ' + (m.tag || '')).toLowerCase().includes(w));
    });
  }, [G, q, own, added, onlyFree, free.length]);
  const carName = v => G?.catalogue?.find(m => m.model === v.model)?.label || v.label || v.model;
  // a police car's picture is filed under its police look, as the old page did
  const keyOf = (model, policeVariant, policeLook, pid) => (pid && carpics.police?.[pid]) || carpics.models?.[model]
    || (policeVariant && carpics.police?.[policeVariant]) || (policeLook && carpics.police?.[model]) || '';
  const carKey = m => !m ? '' : keyOf(m.model, m.variant, m.policeRow, m.pid);
  const pic = key => key && carpics.dir ? html`<img className="sg-row-pic" src=${carpics.dir + key + '-320.webp'}
    alt="" loading="lazy" decoding="async" onError=${e => { e.currentTarget.style.visibility = 'hidden'; }} />` : null;
  const carPic = m => pic(carKey(m));
  const parkedPic = v => pic(keyOf(v?.model, v?.policeVariant, v?.policeLook));
  const carDetail = m => ({title: m.label, tag: m.tag === 'garage_seen' ? 'tested' : 'experimental',
    text: m.reason || T('Parked in a free spot with the record the game writes. Nothing is bought and no money is spent.'),
    ...(carpics.base && carKey(m) ? {car: {model: m.model, base: carpics.base}} : {})});
  const add = m => {
    s.setters.updateGarage(cur => ({
      ...cur,
      add: [...(cur.add || []), {model: m.model, ...(spot ? {spot} : {})}],
    }));
  };
  const untrack = v => {
    const key = v.key;
    if (!key) return;
    s.setters.updateGarage(cur => ({
      ...cur,
      untrack: (cur.untrack || []).includes(key) ? cur.untrack.filter(x => x !== key) : [...(cur.untrack || []), key],
    }));
  };
  const plate = (v, to) => {
    if (!v.key) return;
    s.setters.updateGarage(cur => {
      const plates = {...cur.plates};
      if (!to || to === v.plate) delete plates[v.key];
      else plates[v.key] = {key: v.key, from: v.plate, to};
      return {...cur, plates};
    });
  };
  const parked = (G?.vehicles || []).filter(v => v.property || v.spotId || v.record);
  const max = G?.maxVehicles || 40;
  return html`<${Section} title="GARAGE" blurb="Park any of the game\u2019s cars in the free spots of a garage the save owns, change a plate, or take the tracker out of a car that came with one.">
    ${error ? html`<p className="sg-error">${error.message}</p>` : null}
    ${loading ? html`<${Loading}/>` : null}
    ${G ? html`<${Fragment}>
      <${Group} title=${T('THE GARAGE')}>
        <${Row} label=${T('Cars in the save')} desc=${T('The game\u2019s phone lists 40 vehicles at most. Impounded, stored and undelivered edition cars count towards that.')}
          value=${`${num(G.vehicles?.length || 0)} / ${num(max)}`} />
        <${Row} label=${T('Free indoor spots')} desc=${T('A car goes into one free spot of a garage the save owns. A parking spot may not show in the phone\u2019s vehicle app.')}
          value=${num(free.length)} />
      <//>
      <${Group} title=${T('ADD A CAR')} action=${html`<${Button} variant="small" onClick=${() => setLimit(n => n + 120)} disabled=${models.length <= limit}>${T('Show more')}<//>`}>
        <${Row} label=${T('Search')} desc=${T('Every car the app can add. Experimental models are marked; adding one is not tested on a PS5 yet.')}>
          <${TextField} value=${q} onChange=${v => { setQ(v); setLimit(60); }} placeholder=${T('Search cars')} width=${220}/>
        <//>
        <${Row} label=${T('Put it in')} desc=${T('Pick the spot the next car goes into. Leave it on the first free spot to let the engine choose.')}>
          <${Select} value=${spot} onChange=${setSpot} width=${280}>
            <option value="">${T('First free spot')}</option>
            ${free.map(x => html`<option value=${x.id} key=${x.id}>${x.label} \u00b7 ${T('Spot')} ${x.index + 1}</option>`)}
          <//>
        <//>
        ${models.length ? models.slice(0, limit).map(m => html`<${Row} key=${m.model} id=${'car:' + m.model} leading=${carPic(m)} label=${m.label}
          onActivate=${() => carDetail(m)} onClick=${() => { s.setRowActive('car:' + m.model); s.showDetail(carDetail(m)); }}
          sub=${[m.class, m.tag === 'garage_seen' ? T('Seen in a garage') : T('Not seen in a garage')].filter(Boolean).join(' \u00b7 ')}
          desc=${(m.reason || T('Parked in a free spot with the record the game writes. Nothing is bought and no money is spent.'))
            + (m.tag === 'garage_unseen' ? ' ' + T('Not seen in a garage the game wrote, so it can\u2019t be added.') : '')}
          tag=${m.tag === 'garage_seen' ? 'tested' : 'experimental'} value=${m.owned ? T('Owned') : ''}>
          <${Button} variant="small primary" onClick=${() => add(m)} disabled=${!free.length || m.tag === 'garage_unseen'}
            title=${m.tag === 'garage_unseen' ? T('Not seen in a garage the game wrote, so it can\u2019t be added.') : ''}>${T('Add')}<//>
        <//>`) : html`<${Row} label=${T('No free spot')} desc=${T('Every indoor spot this save owns is taken. Remove a car in the game, or give a garage first.')} value=${''} />`}
      <//>
      <${Group} title=${T('YOUR CARS')}>
        ${parked.length ? parked.slice(0, 80).map(v => {
          const unt = (g.untrack || []).includes(v.key);
          const key = keyOf(v.model, v.policeVariant, v.policeLook);
          const detail = () => ({title: carName(v),
            text: T('Change the plate of a car parked in your garages, or take out a tracker a car came with so a mod shop takes it.'),
            ...(carpics.base && key ? {car: {model: v.model, base: carpics.base}} : {})});
          return html`<${Row} key=${v.guid || v.key || v.model + (v.spotId || '')} id=${'parked:' + (v.key || v.model)} leading=${parkedPic(v)} label=${carName(v)}
            sub=${[v.where, v.plate ? T('Plate') + ' ' + v.plate : '', v.tracked ? T('Tracker') : ''].filter(Boolean).join(' \u00b7 ')}
            desc=${T('Change the plate of a car parked in your garages, or take out a tracker a car came with so a mod shop takes it.')}
            onActivate=${detail} onClick=${() => { s.setRowActive('parked:' + (v.key || v.model)); s.showDetail(detail()); }}
            tag=${v.untagEdit ? 'experimental' : null}>
            ${v.plateEdit ? html`<${TextField} value=${g.plates?.[v.key]?.to ?? v.plate ?? ''} onChange=${val => plate(v, val.toUpperCase())} width=${88}/>` : null}
            ${v.trackerEdit || v.untagEdit ? html`<${Button} variant=${'small' + (unt ? ' primary' : '')} onClick=${() => untrack(v)}>${unt ? T('Tracker will go') : T('Remove tracker')}<//>` : null}
          <//>`;
        }) : html`<${Row} label=${T('No cars with a record yet')} desc=${T('Cars the game has not delivered have no record to change.')} value=${''} />`}
      <//>
      ${G.properties?.length ? html`<${Group} title=${T('PROPERTIES')}>
        ${G.properties.filter(x => x.owned).slice(0, 30).map(p => html`<${Row} key=${p.id} label=${p.label} desc=${T('A property this save already owns, with its garage spots.')} value=${T('Owned')} tag="tested" />`)}
      <//>` : null}
    <//>` : null}
  <//>`;
}
