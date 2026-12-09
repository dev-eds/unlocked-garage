// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
import { Fragment, html } from './../html.js';
import { useStore, useResource } from './../store.js';
import { Button, Group, Loading, Row, Section, Toggle } from './../components.js';
import { T, num } from './../lib.js';

export function ConsumablesScreen() {
  const s = useStore();
  const file = s.slot ? encodeURIComponent(s.slot) : '';
  const {data, loading, error} = useResource('slot', '/api/slot?file=' + file);
  const C = data?.consumables;
  const chosen = who => s.draft.consumables?.[who] || [];
  const toggle = (who, id) => {
    const cur = chosen(who);
    s.setters.setConsumables(who, cur.includes(id) ? cur.filter(x => x !== id) : [...cur, id]);
  };
  const all = () => {
    if (!C) return;
    for (const c of C.characters) {
      const ids = (c.consumables || []).filter(x => x.state !== 'full' && x.state !== 'over').map(x => x.id);
      if (ids.length) s.setters.setConsumables(c.key, ids);
    }
  };
  return html`<${Section} title="CONSUMABLES" blurb="Fill Adrenaline, Zombix, Cigarettes and the Macizo Cigar to the most a character carries. A character who has none gets them too."
    actions=${html`<${Button} variant="primary small" onClick=${all} disabled=${!C || s.busy}>${T('Max all consumables')}<//>`}>
    ${error ? html`<p className="sg-error">${error.message}</p>` : null}
    ${loading ? html`<${Loading}/>` : null}
    ${C ? C.characters.map(c => html`<${Group} key=${c.key} title=${(c.name || c.key).toUpperCase()}>
      ${c.problem ? html`<${Row} label=${T('These consumables cannot be changed in this save')} desc=${c.problem} value=${''} />` : null}
      ${(c.consumables || []).map(x => html`<${Row} key=${x.id} label=${x.label}
        sub=${x.state === 'add' ? T('None carried') : x.state === 'full' ? T('At the most') : x.state === 'over' ? T('Above the most') : `${num(x.value)} / ${num(x.max)}`}
        desc=${T('Sets this consumable to the most a character carries. Applied when you save edits.')}
        tag=${x.state === 'over' ? 'caution' : null}>
        <span className="sg-numtext">${num(x.value)}</span>
        <${Toggle} on=${chosen(c.key).includes(x.id)} disabled=${x.state === 'full' || x.state === 'over'}
          onChange=${() => toggle(c.key, x.id)} label=${x.label}/>
        <span className="sg-max">/ ${num(x.max)}</span>
      <//>`)}
    <//>`) : null}
    <${Group} title=${T('HOW CONSUMABLES WORK')}>
      <${Row} label=${T('One row each')} desc=${T('Each consumable is one row in the character\u2019s pocket. A character who has none gets a row the way the game writes one.')} value=${''} />
      <${Row} label=${T('Nothing else changes')} desc=${T('No money, stat or other item is touched. Food and drinks are kept at the safehouse, not carried.')} value=${''} />
    <//>
  <//>`;
}
