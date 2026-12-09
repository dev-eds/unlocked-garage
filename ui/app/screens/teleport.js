// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
import { Fragment, useMemo, useState } from './../html.js';
import { html } from './../html.js';
import { useStore, useResource } from './../store.js';
import { Button, Group, Loading, NumberField, Row, Section, TextField } from './../components.js';
import { T, nf1, num } from './../lib.js';

export function TeleportScreen() {
  const s = useStore();
  const file = s.slot ? encodeURIComponent(s.slot) : '';
  const {data: W, loading, error} = useResource('world', '/api/world?file=' + file);
  const Tp = W?.teleport;
  const [q, setQ] = useState('');
  const [limit, setLimit] = useState(60);
  const cur = s.draft.world?.teleport;
  const spots = useMemo(() => {
    const words = q.trim().toLowerCase().split(/\s+/).filter(Boolean);
    const list = Tp?.spots || [];
    if (!words.length) return list;
    return list.filter(x => words.every(w => (x.label + ' ' + x.area).toLowerCase().includes(w)));
  }, [Tp, q]);
  const setSpot = id => s.setters.updateWorld(w => ({...w, teleport: {spot: id}}));
  const setCustom = (k, v) => s.setters.updateWorld(w => {
    const base = w.teleport?.custom || {x: Tp?.position?.x ?? 0, y: Tp?.position?.y ?? 0, z: Tp?.position?.z ?? 0};
    return {...w, teleport: {custom: {...base, [k]: v}}};
  });
  const clear = () => s.setters.updateWorld(w => {
    const n = {...w};
    delete n.teleport;
    return n;
  });
  const chosen = cur?.spot ? Tp?.spots?.find(x => x.id === cur.spot) : null;
  const custom = cur?.custom;
  return html`<${Section} title="TELEPORT" blurb="Where the save loads in. Put a marker on walkable ground, pick one of the named places, or type an x, y and z. Experimental: keep a backup.">
    ${error ? html`<p className="sg-error">${error.message}</p>` : null}
    ${loading ? html`<${Loading}/>` : null}
    ${Tp ? html`<${Fragment}>
      <${Group} title=${T('WHERE THE SAVE LOADS IN')}>
        <${Row} label=${T('Character')} desc=${T('Only the character the save was made as moves. The car they parked stays where it is.')}
          value=${Tp.character === 'jason' ? 'Jason' : 'Lucia'} tag="experimental" />
        <${Row} label=${T('Position')} desc=${T('Where the spawn script loads the player in, followed by PlayerPed\u2019s copy.')}
          value=${Tp.position ? `${nf1.format(Tp.position.x)}, ${nf1.format(Tp.position.y)}, ${nf1.format(Tp.position.z)}` : ''} />
        <${Row} label=${T('Area')} desc=${T('A rough area name for the current position.')} value=${Tp.area || ''} />
        <${Row} label=${T('Chosen marker')} desc=${T('What will be written when you save edits.')}
          value=${chosen ? chosen.label : custom ? `${nf1.format(custom.x)}, ${nf1.format(custom.y)}, ${nf1.format(custom.z)}` : T('None')}>
          ${cur ? html`<${Button} variant="small" onClick=${clear}>${T('Clear')}<//>` : null}
        <//>
      <//>
      <${Group} title=${T('NAMED PLACES')}>
        <${Row} label=${T('Search')} desc=${T('Search the named places by name or area.')}>
          <${TextField} value=${q} onChange=${v => { setQ(v); setLimit(60); }} placeholder=${T('Search places')} width=${220}/>
        <//>
        ${spots.slice(0, limit).map(x => html`<${Row} key=${x.id} label=${x.label} sub=${[x.area, x.kind === 'save' ? T('from the save') : T('walkable ground')].filter(Boolean).join(' \u00b7 ')}
          desc=${T('Loads the player at this named place, on the walkable ground at street level.')}
          value=${cur?.spot === x.id ? T('Picked') : ''} tag=${x.high ? 'caution' : null}>
          <${Button} variant=${'small' + (cur?.spot === x.id ? ' primary' : '')} onClick=${() => setSpot(x.id)}>${cur?.spot === x.id ? T('Picked') : T('Pick')}<//>
        <//>`)}
        ${spots.length > limit ? html`<${Row} label=${T('Show more places')} value=${num(spots.length - limit) + ' ' + T('more')}>
          <${Button} variant="small" onClick=${() => setLimit(n => n + 120)}>${T('Show more')}<//>
        <//>` : null}
      <//>
      <${Group} title=${T('TYPE A POSITION')}>
        <${Row} label=${T('X')} desc=${T('A point on walkable ground. Water and places where no one can walk are refused.')}>
          <${NumberField} value=${custom?.x ?? Tp.bounds?.x?.[0] ?? 0} min=${Tp.bounds?.x?.[0]} max=${Tp.bounds?.x?.[1]}
            step=${1} integer=${false} width=${100} onChange=${v => setCustom('x', v)} />
        <//>
        <${Row} label=${T('Y')} desc=${T('A point on walkable ground.')}>
          <${NumberField} value=${custom?.y ?? Tp.bounds?.y?.[0] ?? 0} min=${Tp.bounds?.y?.[0]} max=${Tp.bounds?.y?.[1]}
            step=${1} integer=${false} width=${100} onChange=${v => setCustom('y', v)} />
        <//>
        <${Row} label=${T('Z')} desc=${T('Height. Unlocked Garage adds 1.5 m above the walkable surface so the player drops a little rather than loading into the ground.')}>
          <${NumberField} value=${custom?.z ?? Tp.position?.z ?? 0} min=${Tp.bounds?.z?.[0]} max=${Tp.bounds?.z?.[1]}
            step=${0.5} integer=${false} width=${100} onChange=${v => setCustom('z', v)} />
        <//>
      <//>
      <${Group} title=${T('GOOD TO KNOW')}>
        <${Row} label=${T('Experimental')} desc=${T('Street markers loaded on a PS5 in the owner\u2019s test, but a rooftop or upper-floor marker can load the player under a bridge or overpass. Keep a backup.')} value=${T('Careful')} tag="experimental" />
        <${Row} label=${T('Water and roofs')} desc=${T('The map and heights are derived from the game\u2019s own files. A marker is placed on the game\u2019s walkable ground at street level, 8 m square, plus 1.5 m.')} value=${''} />
      <//>
    <//>` : null}
  <//>`;
}
