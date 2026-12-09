// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
import { Fragment, html } from './../html.js';
import { useStore, useResource } from './../store.js';
import { Button, Group, Loading, NumberField, Row, Section, Toggle } from './../components.js';
import { T, nf, nf2, riskText, sentence } from './../lib.js';

const CATS = [
  ['progress', 'PROGRESS'],
  ['skills', 'SKILLS'],
  ['time', 'TIME AND DISTANCE'],
  ['earnings', 'MONEY EARNED'],
  ['wanted', 'WANTED LEVELS'],
  ['records', 'RECORDS'],
  ['trophies', 'TROPHY COUNTERS'],
  ['gadgets', 'GADGETS'],
];

const isBool = e => e?.type === 'bool' || typeof e?.value === 'boolean';

function shownValue(f, e) {
  if (f.unit === 'ms') return +(Number(e.value) / 3600000).toFixed(2);
  if (f.unit === 'distance') return +(Number(e.value) / 1000).toFixed(2);
  if (f.unit === 'percent') return +Number(e.value).toFixed(2);
  return e.value;
}
function rawValue(f, v) {
  if (f.unit === 'ms') return Math.round(Number(v) * 3600000);
  if (f.unit === 'distance') return Math.round(Number(v) * 1000);
  return Number(v);
}
function unitText(f, raw) {
  const v = f.unit === 'ms' ? raw / 3600000 : f.unit === 'distance' ? raw / 1000 : raw;
  if (f.unit === 'percent') return nf2.format(v) + '%';
  if (f.unit === 'money') return '$' + nf.format(Math.round(v));
  if (f.unit === 'ms') return nf2.format(v) + ' ' + T('hours');
  if (f.unit === 'distance') return nf2.format(v) + ' km';
  return nf.format(v);
}
const fieldStep = f => (['percent', 'ms', 'distance'].includes(f.unit) ? 0.1 : 1);
const fieldInt = f => !['percent', 'ms', 'distance'].includes(f.unit);

export function StatsScreen() {
  const s = useStore();
  const file = s.slot ? encodeURIComponent(s.slot) : '';
  const {data, loading, error} = useResource('slot', '/api/slot?file=' + file);
  const d = s.draft.stats;
  const features = data?.featured || [];
  const cur = (f, e) => d[e.group + ':' + e.row]?.newValue ?? e.value;
  const set = (f, e, v) => s.setters.setStat(f, e, isBool(e) ? v : rawValue(f, v));
  const maxFeature = f => {
    if (f.max == null) return;
    f.entries.forEach(e => set(f, e, isBool(e) ? true : shownValue(f, {...e, value: f.max})));
  };
  const maxAll = () => features.forEach(f => {
    if (f.max == null) return;
    f.entries.forEach(e => s.setters.setStat(f, e, isBool(e) ? true : f.max));
  });
  return html`<${Section} title="STATS" blurb="Stats named the way the game\u2019s own stats screens name them, each with the maximum the game itself holds. Max all stats never lowers one."
    actions=${html`<${Button} variant="small" onClick=${maxAll} disabled=${!features.length || s.busy}>${T('Max all stats')}<//>`}>
    ${error ? html`<p className="sg-error">${error.message}</p>` : null}
    ${loading ? html`<${Loading}/>` : null}
    ${!loading && !features.length ? html`<p className="sg-empty">${T('This save does not show these stats.')}</p>` : null}
    ${CATS.map(([cat, label]) => {
      const list = features.filter(f => f.category === cat);
      if (!list.length) return null;
      return html`<${Group} key=${cat} title=${label}>
        ${list.map(f => {
          const many = f.entries.length > 1;
          return f.entries.map((e, i) => {
            const key = e.group + ':' + e.row;
            const name = many && e.owner === 1 ? 'Lucia' : many && e.owner === 2 ? 'Jason' : '';
            const labelText = T(f.label) + (name ? ' (' + T(name) + ')' : '');
            const help = T(f.help || '') + (f.max != null ? ' ' + T('Max') + ' ' + unitText(f, f.max) + '.' : '');
            return html`<${Row} key=${key} label=${labelText} desc=${help} tag=${f.risk}
              value=${isBool(e) ? '' : unitText(f, cur(f, e))}>
              <span className="sg-was">${d[key] ? T('was') + ' ' + unitText(f, e.value) : ''}</span>
              ${isBool(e)
                ? html`<${Toggle} on=${!!cur(f, e)} onChange=${v => set(f, e, v)} label=${labelText}/>`
                : html`<${Fragment}>
                    <${Button} variant="small" onClick=${() => maxFeature(f)} disabled=${f.max == null || Number(cur(f, e)) >= Number(f.max)}>${T('Max')}<//>
                    <${NumberField} value=${shownValue(f, {value: cur(f, e)})} min=${0}
                      max=${shownValue(f, {value: f.max})} step=${fieldStep(f)} integer=${fieldInt(f)}
                      width=${88} prefix=${f.unit === 'money' ? '$' : ''}
                      suffix=${f.unit === 'percent' ? '%' : f.unit === 'ms' ? T('h') : f.unit === 'distance' ? 'km' : ''}
                      onChange=${v => set(f, e, v)} />
                  <//>`}
            <//>`;
          });
        })}
      <//>`;
    })}
  <//>`;
}
