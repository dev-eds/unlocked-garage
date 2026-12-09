// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
import { Fragment, useMemo, useState } from './../html.js';
import { html } from './../html.js';
import { useStore, useResource } from './../store.js';
import { Button, Group, Loading, NumberField, Row, Section, Select, TextField, Toggle } from './../components.js';
import { T, nf, num } from './../lib.js';

const SAFE_MAX = {int64: 999999999999, int32: 9999999, u32: 9999999, int16: 9999, u8: 99, float: 999999999};
const OWNERS = ['Total', 'Lucia', 'Jason'];

export function AllStatsScreen() {
  const s = useStore();
  const file = s.slot ? encodeURIComponent(s.slot) : '';
  const {data, loading, error} = useResource('stats', '/api/stats?file=' + file);
  const [q, setQ] = useState('');
  const [group, setGroup] = useState('');
  const [limit, setLimit] = useState(200);
  const rows = useMemo(() => {
    const out = [];
    for (const g of data?.groups || []) {
      for (let i = 0; i < g.value.length; i++) {
        const base = g.base[i], qual = g.qual[i], owner = g.owner[i], raw = g.value[i];
        const label = data.labels?.[g.key + ':' + base] || data.names?.base?.[base] || data.names?.qual?.[qual]
          || (data.names?.owner?.[owner] ? data.names.owner[owner] + ' \u00b7 ' : '') + g.key + ' #' + i;
        out.push({g: g.key, i, base, qual, owner, raw, type: g.type, label, means: data.means?.[g.key + ':' + base]?.text || ''});
      }
    }
    return out;
  }, [data]);
  const list = useMemo(() => {
    const words = q.trim().toLowerCase().split(/\s+/).filter(Boolean);
    return rows.filter(x => {
      if (group && x.g !== group) return false;
      if (!words.length) return true;
      const hay = (x.label + ' ' + x.means + ' ' + x.g + ' ' + OWNERS[x.owner] + ' ' + x.type).toLowerCase();
      return words.every(w => hay.includes(w));
    });
  }, [rows, q, group]);
  const d = s.draft.stats;
  const cur = x => d[x.g + ':' + x.i]?.newValue ?? x.raw;
  const cap = x => SAFE_MAX[x.type] ?? 2147483647;
  const set = (x, v) => s.setters.setStat({label: x.label, unit: x.type === 'bool' ? 'flag' : 'count'},
    {group: x.g, row: x.i, base: x.base, qual: x.qual, owner: x.owner, type: x.type, value: x.raw}, v);
  return html`<${Section} title="EVERY STAT" blurb="Every stat in the save, searchable. Where the game\u2019s own wording is unknown, a plain description of what the stat holds is shown instead.">
    ${error ? html`<p className="sg-error">${error.message}</p>` : null}
    ${loading ? html`<${Loading}/>` : null}
    <${Group} title=${T('FILTER')}>
      <${Row} label=${T('Search')} desc=${T('Search by the game\u2019s name, a description, an owner, a type or the section hash.')}>
        <${TextField} value=${q} onChange=${v => { setQ(v); setLimit(200); }} placeholder=${T('Search every stat')} width=${240}/>
      <//>
      <${Row} label=${T('Section')} desc=${T('A stat lives in one of the save\u2019s typed groups.')}>
        <${Select} value=${group} onChange=${v => { setGroup(v); setLimit(200); }} width=${220}>
          <option value="">${T('Every section')}</option>
          ${(data?.groups || []).map(g => html`<option key=${g.key} value=${g.key}>${g.key} \u00b7 ${g.type}</option>`)}
        <//>
      <//>
      <${Row} label=${T('Rows')} desc=${T('Showing the first rows that match. Narrow the search to reach the rest.')} value=${`${num(Math.min(list.length, limit))} / ${num(list.length)}`} />
      <${Row} label=${T('Careful')} desc=${T('These are raw values. A wrong number can break the save. Prefer the Stats, Money, World and Completion tabs for the stats they name.')} value=${T('Can break your save')} tag="danger" />
    <//>
    ${list.slice(0, limit).map(x => html`<${Row} key=${x.g + ':' + x.i} label=${x.label}
      sub=${[OWNERS[x.owner], x.type, x.means].filter(Boolean).join(' \u00b7 ')}
      desc=${T('A raw stat in section') + ' ' + x.g + '. ' + (x.means ? T('It stands for') + ' ' + x.means + '. ' : '') + T('Changing it can break the save.')}>
      ${x.type === 'bool'
        ? html`<${Toggle} on=${!!cur(x)} onChange=${v => set(x, v)} label=${x.label}/>`
        : html`<${Button} variant="small" onClick=${() => set(x, cap(x))}>${T('Max')}<//>`}
      ${x.type === 'bool' ? null : html`<${NumberField} value=${cur(x)} min=${0} max=${cap(x)} integer=${x.type !== 'float'}
        step=${x.type === 'float' ? 0.1 : 1} width=${100} onChange=${v => set(x, v)} />`}
    <//>`)}
    ${list.length > limit ? html`<${Row} label=${T('Show more')} value=${num(list.length - limit) + ' ' + T('more')}>
      <${Button} variant="small" onClick=${() => setLimit(n => n + 300)}>${T('Show more')}<//>
    <//>` : null}
    ${!loading && data && !list.length ? html`<p className="sg-empty">${T('No stat matches.')}</p>` : null}
  <//>`;
}
