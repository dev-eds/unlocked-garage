// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
import { useEffect, useState } from './../html.js';
import { html } from './../html.js';
import { useStore, useResource } from './../store.js';
import { Button, Group, Loading, NumberField, Row, Section, TextField, Toggle } from './../components.js';
import { api } from './../api.js';
import { T, bytes, num } from './../lib.js';

export function SaveDataScreen() {
  const s = useStore();
  const file = s.slot ? encodeURIComponent(s.slot) : '';
  const {data, loading, error} = useResource('savedata', '/api/savedata?file=' + file);
  const [section, setSection] = useState('');
  const [path, setPath] = useState([]);
  const [node, setNode] = useState(null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  const sec = data?.sections?.find(x => x.hash === section);
  const readOnly = sec?.readOnly || node?.readOnly || node?.risky;

  async function open(hash, p = []) {
    setSection(hash); setPath(p); setNode(null); setBusy(true); setErr('');
    try {
      const out = await api('/api/savedata?file=' + file + '&section=' + hash + '&path=' + encodeURIComponent(JSON.stringify(p)));
      setNode(out);
    } catch (e) {
      setErr(e.message || 'This section could not be read.');
    } finally { setBusy(false); }
  }
  useEffect(() => { if (section && (!node || node.section !== section)) open(section, path); }, [section]);

  const go = (m) => open(section, [...path, m.key]);
  const up = () => {
    if (!path.length) { setSection(''); setNode(null); setPath([]); return; }
    open(section, path.slice(0, -1));
  };
  const set = (m, v) => {
    s.setters.setRaw(section, [...path, m.key], m.raw, v, m.label || m.key);
  };
  const value = m => s.draft.raw?.[section + ':' + JSON.stringify([...path, m.key])]?.newValue ?? m.raw;
  return html`<${Section} title="SAVE DATA" blurb="Every section of the save. Any number or true/false value can be changed; text, the story flow, heists, vehicle records and the map\u2019s fog stay read-only.">
    ${error ? html`<p className="sg-error">${error.message}</p>` : null}
    ${loading ? html`<${Loading}/>` : null}
    ${!section && data ? html`<${Group} title=${T('SECTIONS')}>
      ${(data.sections || []).map(x => html`<${Row} key=${x.hash} label=${x.name || x.hash} sub=${x.hash}
        desc=${x.readOnly ? T('Read only:') + ' ' + x.readOnly : T('Open this section of the save.')}
        value=${bytes(x.bytes)} tag=${x.risky ? 'danger' : x.readOnly ? 'caution' : null}>
        <${Button} variant="small" onClick=${() => open(x.hash)}>${T('Open')}<//>
      <//>`)}
    <//>` : null}
    ${section ? html`<${Group} title=${sec?.name || section} action=${html`<${Button} variant="small" onClick=${up}>${path.length ? T('Back') : T('Sections')}<//>`}>
      <${Row} label=${sec?.name || section} sub=${section + (path.length ? ' \u00b7 ' + path.join(' \u00b7 ') : '')}
        desc=${sec?.readOnly || T('Values in this section, up to 200 at a time.')}
        value=${node ? num(node.total) + ' ' + T('values') : ''} tag=${sec?.risky ? 'danger' : sec?.readOnly ? 'caution' : null} />
      ${readOnly ? html`<${Row} label=${T('Read only')} desc=${readOnly === true ? T('This section is protected.') : String(readOnly)} value=${T('Locked')} tag="caution" />` : null}
      ${err ? html`<p className="sg-error">${err}</p>` : null}
      ${busy ? html`<${Loading}/>` : null}
      ${!busy && node ? (node.items || []).map(m => {
        const full = [...path, m.key];
        const locked = readOnly || m.readOnly;
        const kind = m.kind;
        if (kind === 'object' || kind === 'list') {
          return html`<${Row} key=${m.key} label=${m.label || m.key} sub=${m.key + ' \u00b7 ' + kind}
            desc=${T('Open this part of the section.')} value=${m.count != null ? num(m.count) : ''}>
            <${Button} variant="small" onClick=${() => go(m)}>${T('Open')}<//>
          <//>`;
        }
        const orig = m.raw;
        const v = value(m);
        const means = m.means?.text;
        return html`<${Row} key=${m.key} label=${m.label || m.key} sub=${[m.key, kind, means].filter(Boolean).join(' \u00b7 ')}
          desc=${(m.readOnly ? T('Read only.') + ' ' : '') + T('Changing a raw value can break the save.')}
          tag=${m.readOnly ? 'caution' : null}>
          ${kind === 'bool'
            ? html`<${Toggle} on=${v === true || v === 'true'} disabled=${locked} onChange=${on => set(m, on)} label=${m.label}/>`
            : kind === 'int' || kind === 'float'
              ? html`<${Button} variant="small" onClick=${() => set(m, kind === 'int' ? 9999999 : 999999999)} disabled=${locked}>${T('Max')}<//>`
              : null}
          ${kind === 'int' || kind === 'float'
            ? html`<${NumberField} value=${Number(v)} min=${m.min} max=${m.max} integer=${kind === 'int'} step=${kind === 'float' ? 0.1 : 1}
                width=${110} disabled=${locked} onChange=${val => set(m, val)} />`
            : kind === 'bool' ? null
            : html`<${TextField} value=${String(v ?? '')} width=${180} disabled=${locked} onChange=${val => set(m, val)} />`}
        <//>`;
      }) : null}
      ${node && node.items?.length < node.total ? html`<${Row} label=${T('More values')} value=${num(node.total - node.items.length)} />` : null}
    <//>` : null}
  <//>`;
}
