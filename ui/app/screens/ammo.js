// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
import { Fragment, html } from './../html.js';
import { useStore, useResource } from './../store.js';
import { Button, Group, Loading, NumberField, Row, Section, Toggle } from './../components.js';
import { T, num, whoOfInv } from './../lib.js';

const gunTone = g => g.experimental ? 'experimental' : g.ps5Tested ? 'tested' : null;

export function AmmoScreen() {
  const s = useStore();
  const file = s.slot ? encodeURIComponent(s.slot) : '';
  const {data, loading, error} = useResource('slot', '/api/slot?file=' + file);
  const d = s.draft.ammo;
  const ammo = data?.ammo || [];
  const guns = data?.guns;
  const missing = data?.missingAmmo;
  const cur = a => d[a.inv + ':' + a.idx]?.newValue ?? a.value;
  const set = (a, v) => s.setters.setAmmo(a, v);
  const full = a => a.full ?? a.max;
  const fillWho = inv => ammo.filter(a => a.inv === inv && cur(a) < full(a)).forEach(a => set(a, full(a)));
  const chosenGuns = who => s.draft.guns?.[who] || [];
  const toggleGun = (who, id) => {
    const cur = chosenGuns(who);
    s.setters.setGuns(who, cur.includes(id) ? cur.filter(x => x !== id) : [...cur, id]);
  };
  const chosenMiss = who => s.draft.missingAmmo?.[who] || [];
  const toggleMiss = (who, id) => {
    const cur = chosenMiss(who);
    s.setters.setMissingAmmo(who, cur.includes(id) ? cur.filter(x => x !== id) : [...cur, id]);
  };
  return html`<${Section} title="GUNS AND AMMO" blurb="Refill every ammo type, add a gun a character is missing, or add ordinary ammo it does not carry yet. Added guns go to the car\u2019s trunk, as a bought gun does."
    actions=${html`<${Fragment}>
      <${Button} variant="small" onClick=${() => { fillWho(0); fillWho(1); }}>${T('Fill every ammo type')}<//>
    <//>`}>
    ${error ? html`<p className="sg-error">${error.message}</p>` : null}
    ${loading ? html`<${Loading}/>` : null}
    ${[0, 1].map(inv => html`<${Group} key=${inv} title=${(whoOfInv(inv) + ' \u00b7 ' + T('AMMO')).toUpperCase()}>
      ${ammo.filter(a => a.inv === inv).map(a => html`<${Row} key=${inv + ':' + a.idx} label=${a.label}
        sub=${a.full != null ? T('Full load') + ' ' + num(a.full) : T('No full load known')}
        desc=${a.full != null ? T('The most the game keeps for this ammo. A PS5 cut larger amounts back to the full load.') : T('No full load is known for this ammo, so up to 9,999 is allowed. Not tested on a PS5.')}
        tag=${a.full != null ? 'tested' : 'experimental'}>
        <${Button} variant="small" onClick=${() => set(a, full(a))} disabled=${cur(a) >= full(a)}>${T('Max')}<//>
        <${NumberField} value=${cur(a)} min=${0} max=${a.max} width=${84} onChange=${v => set(a, v)} />
      <//>`)}
    <//>`)}
    ${guns ? html`<${Group} title=${T('ADD GUNS')} action=${html`<label className="sg-inline-toggle"><${Toggle} on=${s.exp} onChange=${s.setExp}/>${T('Experimental')}</label>`}>
      ${guns.characters.map(c => html`<${Group} key=${c.key} title=${(c.name || c.key).toUpperCase()}>
        ${c.problem ? html`<${Row} label=${T('These guns cannot be added to this save')} desc=${c.problem} value=${''} />` : null}
        ${(c.offered || []).map(g => html`<${Row} key=${g.id} label=${g.label || g.id} sub=${g.kind}
          desc=${T('Add this gun with the kit and parts the game gives a gun you buy. It goes to the car\u2019s trunk.')}
          value=${g.rows ? `${g.rows} ${T('rows')}` : ''} tag=${g.ps5Tested ? 'tested' : null}>
          <${Button} variant=${'small' + (chosenGuns(c.key).includes(g.id) ? ' primary' : '')} onClick=${() => toggleGun(c.key, g.id)}>
            ${chosenGuns(c.key).includes(g.id) ? T('Picked') : T('Add')}
          <//>
        <//>`)}
        ${s.exp ? (c.experimental || []).map(g => html`<${Row} key=${g.id} label=${g.label || g.id} sub=${g.kind}
          desc=${T('An additional gun whose default kit and parts come from game-written saves. Experimental: not tested on a PS5 yet.')}
          tag="experimental" value=${g.rows ? `${g.rows} ${T('rows')}` : ''}>
          <${Button} variant=${'small' + (chosenGuns(c.key).includes(g.id) ? ' primary' : '')} onClick=${() => toggleGun(c.key, g.id)}>
            ${chosenGuns(c.key).includes(g.id) ? T('Picked') : T('Add')}
          <//>
        <//>`) : null}
        ${(c.owned || []).length ? html`<${Row} label=${T('Guns this character already has')} desc=${T('A gun already there is skipped, so the same edit applied again changes nothing.')}
          value=${num(c.owned.length)} />` : null}
      <//>`)}
    <//>` : null}
    ${missing ? html`<${Group} title=${T('ORDINARY AMMO THE CHARACTERS DO NOT CARRY')} action=${html`<span className="sg-tag experimental">${T('Experimental')}</span>`}>
      ${missing.characters.map(c => html`<${Fragment} key=${c.key}>
        ${(c.missing || []).map(m => html`<${Row} key=${c.key + ':' + m.id} label=${m.label} sub=${c.name}
          desc=${T('Adds one full load of this ordinary ammo type. Experimental, not tested on a PS5 yet.')} tag="experimental">
          <${Toggle} on=${chosenMiss(c.key).includes(m.id)} onChange=${() => toggleMiss(c.key, m.id)} label=${m.label}/>
        <//>`)}
      <//>`)}
    <//>` : null}
  <//>`;
}
