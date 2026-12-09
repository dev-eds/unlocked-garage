// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
import { useEffect, useMemo, useState } from './../html.js';
import { html } from './../html.js';
import { useStore, useResource } from './../store.js';
import { Button, Group, Loading, Row, Section, Select, TextField, Toggle } from './../components.js';
import { View3D } from './../view3d.js';
import { T, num, sentence } from './../lib.js';

const CATS = [
  ['', 'Everything'], ['tops', 'Tops'], ['bottoms', 'Bottoms'], ['shoes', 'Shoes'], ['underwear', 'Underwear'],
  ['hats', 'Hats'], ['glasses', 'Glasses'], ['jewellery', 'Jewellery'], ['bags', 'Bags'], ['cosmetics', 'Makeup'],
  ['hair', 'Hair'], ['piercings', 'Piercings'], ['tattoos', 'Tattoos'], ['gear', 'Gear'], ['weapons', 'Weapons'],
  ['phone', 'Phone'], ['other', 'Other'],
];
const TAG_TEXT = {
  game: 'Seen in a game-written save', edited: 'Only seen in edited saves', edition: 'Edition or bonus item',
  story: 'Story item', watch: 'Luxury watch', gamedata: 'From a game outfit', itemdb: "From the game's item database",
  anycamo: 'A camo for any gun',
};

// the game's own name for a garment (engine/garments.py), and the wardrobe thumbnails from the 3D assets
function useGarmentNames() {
  const res = useResource('garments', '/api/garments');
  return useMemo(() => new Map((res.data?.garments || []).map(g => [g.id, g])), [res.data]);
}
function useThumbs() {
  const [thumbs, setThumbs] = useState({base: '', manifest: null, sets: {lucia: new Set(), jason: new Set()}});
  useEffect(() => {
    let dead = false;
    (async () => {
      try {
        const m = await (await fetch('/api/models3d', {cache: 'no-store'})).json();
        const base = m?.assets?.base;
        if (!base || dead) return;
        const opts = {credentials: 'omit', referrerPolicy: 'no-referrer', mode: 'cors', cache: 'no-cache'};
        const [tr, mr] = await Promise.all([
          fetch(new URL('thumbs/manifest.json', base).href, opts),
          fetch(new URL('manifest.json', base).href, opts),
        ]);
        const j = tr.ok ? await tr.json() : null, manifest = mr.ok ? await mr.json() : null;
        if (!dead) setThumbs({base, manifest, sets: {lucia: new Set(j?.items?.lucia || []), jason: new Set(j?.items?.jason || [])}});
      } catch { /* no thumbnails: the rows keep their names */ }
    })();
    return () => { dead = true; };
  }, []);
  return thumbs;
}

export function WardrobeScreen() {
  const s = useStore();
  const file = s.slot ? encodeURIComponent(s.slot) : '';
  const catalog = useResource('catalog', '/api/items/catalog');
  const items = useResource('items', '/api/items?file=' + file);
  const names = useGarmentNames();
  const thumbs = useThumbs();
  const [who, setWho] = useState('lucia');
  const [cat, setCat] = useState('');
  const [q, setQ] = useState('');
  const [include, setInclude] = useState(false);
  const [limit, setLimit] = useState(80);
  const [view3d, setView3d] = useState(null);          // {who, item} while the 3D lightbox is open
  const char = items.data?.characters?.find(x => x.key === who);
  const have = useMemo(() => new Set(char?.have || []), [char]);
  const picked = s.draft.items || [];
  const pickedIds = useMemo(() => new Set(picked.filter(x => x.owner === who).map(x => x.item)), [picked, who]);
  const list = useMemo(() => {
    const all = catalog.data?.items || [];
    const words = q.trim().toLowerCase().split(/\s+/).filter(Boolean);
    return all.filter(it => {
      if (cat && it.cat !== cat) return false;
      if (!include && (it.tg || []).some(t => t === 'story' || t === 'watch')) return false;
      if (have.has(it.id) || pickedIds.has(it.id)) return false;
      if (!words.length) return true;
      const g = names.get(it.id);
      const hay = [it.t, it.k, it.cat, ...(it.tg || []), g?.readable, g?.label].filter(Boolean).join(' ').toLowerCase();
      return words.every(w => hay.includes(w));
    });
  }, [catalog.data, cat, q, include, have, pickedIds, names]);
  const addAll = () => {
    if (!char) return;
    const free = Math.max(0, (items.data?.itemMax || 4096) - (char.items || 0));
    const eligible = list.filter(it => ['tops', 'bottoms', 'shoes', 'underwear', 'hats', 'glasses', 'jewellery', 'bags', 'cosmetics', 'piercings', 'other'].includes(it.cat));
    const take = eligible.slice(0, free).map(it => ({owner: who, item: it.id}));
    if (!take.length) return;
    if (!window.confirm(`${T('Add')} ${num(take.length)} ${T('items to')} ${who === 'lucia' ? 'Lucia' : 'Jason'}? ${T('Save edits to apply them.')}`)) return;
    s.setters.addItems(take);
    s.say(`${take.length} items picked for ${who === 'lucia' ? 'Lucia' : 'Jason'}. Save edits to add them.`, 'good');
  };
  const tagOf = it => {
    const tags = it.tg || [];
    if (tags.includes('game')) return 'tested';
    if (tags.includes('edition') || tags.includes('story') || tags.includes('watch')) return 'caution';
    return 'experimental';
  };
  const tagText = it => (it.tg || []).map(t => TAG_TEXT[t]).filter(Boolean).join(' \u00b7 ');
  // the game's name for the item (e.g. "247 Truck Tank (White)"), its variant, and its picture from the 3D assets
  const nameOf = it => {
    const g = names.get(it.id);
    return (g?.readable || '').replace(/,\s*style\s.*$/i, '') || g?.label || it.t || [sentence(it.cat), it.k].filter(Boolean).join(' \u00b7 ') || it.id;
  };
  const variantOf = it => {
    const g = names.get(it.id);
    return (g?.readable || '').match(/, (style\s.*)$/i)?.[1] || g?.label || it.k || '';
  };
  const has3d = it => !!thumbs.manifest?.garments_by_item?.[`${who}:${it.id}`]?.length;
  const picOf = it => {
    const set = thumbs.sets[who];
    if (!thumbs.base || !set?.has(it.id)) return null;
    return html`<img className="sg-row-pic" src=${new URL(`thumbs/${who}/${it.id}.webp`, thumbs.base).href}
      alt="" loading="lazy" decoding="async" crossorigin="anonymous"
      onError=${e => { e.currentTarget.style.visibility = 'hidden'; }} />`;
  };
  return html`<${Section} title="WARDROBE AND GEAR" blurb="Add clothing in every colour, makeup, hair, tattoos, phone cases and mods, weapons and parts to Lucia or Jason. Nothing is worn or fitted: do that in the game."
    actions=${html`<${Button} variant="small" onClick=${addAll} disabled=${!list.length || !char}>${T('Add all shown')}<//>`}>
    <${Group} title=${T('PICK A CHARACTER')}>
      <${Row} label=${T('Character')} desc=${T('Items are added to this character\u2019s inventory. Nothing already owned is added again.')}>
        <${Select} value=${who} onChange=${setWho} width=${180}>
          <option value="lucia">${T('Lucia')}</option><option value="jason">${T('Jason')}</option>
        <//>
      <//>
      <${Row} label=${T('Items this character owns')} desc=${T('The save keeps this many inventory entries. A character can hold up to ' + num(items.data?.itemMax || 5328) + ' entries; ' + num(items.data?.itemLimit || 4095) + ' is the usual size.')}
        value=${char ? `${num(char.items)}${items.data?.itemMax ? ' / ' + num(items.data.itemMax) : ''}` : ''} />
    <//>
    <${Group} title=${T('CATALOGUE')}>
      <${Row} label=${T('Search')} desc=${T('Type a name, a kind or a category. Plurals and accents are forgiven.')}>
        <${TextField} value=${q} onChange=${v => { setQ(v); setLimit(80); }} placeholder=${T('Search clothes and gear')} width=${220}/>
      <//>
      <${Row} label=${T('Category')} desc=${T('Only show one kind of item.')}>
        <${Select} value=${cat} onChange=${v => { setCat(v); setLimit(80); }} width=${190}>
          ${CATS.map(([k, label]) => html`<option value=${k}>${T(label)}</option>`)}
        <//>
      <//>
      <${Row} label=${T('Include story items and watches')} desc=${T('A mission can get stuck when its outfit is already owned. Gang hideouts hand out luxury watches, and owning one first may stop a hideout\u2019s watch counting as picked up.')}>
        <${Toggle} on=${include} onChange=${setInclude} label=${T('Include story items and watches')}/>
      <//>
      <${Row} label=${T('Items found')} desc=${T('Only items this character does not own and has not picked are shown.')} value=${num(list.length)} />
    <//>
    ${items.error || catalog.error ? html`<p className="sg-error">${(items.error || catalog.error).message}</p>` : null}
    ${items.loading || catalog.loading ? html`<${Loading}/>` : null}
    ${list.length ? html`<${Group} title=${(who === 'lucia' ? 'LUCIA' : 'JASON') + ' \u00b7 ' + T('ADD ITEMS')}>
      ${list.slice(0, limit).map(it => html`<${Row} key=${it.id} leading=${picOf(it)} label=${nameOf(it)}
        sub=${[variantOf(it), sentence(it.cat), it.k].filter(Boolean).join(' \u00b7 ')}
        desc=${(tagText(it) || T('Added the way research saves write it.')) + ' ' + T('Nothing is worn or fitted; do that in the game.')}
        tag=${tagOf(it)}>
        ${has3d(it) ? html`<${Button} variant="small" onClick=${e => { e.stopPropagation(); setView3d({who, item: it}); }}>3D<//>` : null}
        <${Button} variant="small" onClick=${() => s.setters.toggleItem(who, it.id)}>${pickedIds.has(it.id) ? T('Picked') : T('Add')}<//>
      <//>`)}
      ${list.length > limit ? html`<${Row} label=${T('Show more')} value=${num(list.length - limit) + ' ' + T('more')}>
        <${Button} variant="small" onClick=${() => setLimit(n => n + 120)}>${T('Show more')}<//>
      <//>` : null}
    <//>` : (!items.loading && !catalog.loading ? html`<p className="sg-empty">${T('Nothing matches. Try another word or category.')}</p>` : null)}
    ${picked.length ? html`<${Group} title=${T('PICKED ITEMS')}>
      ${picked.map(x => html`<${Row} key=${x.owner + ':' + x.item} label=${x.owner === 'jason' ? T('Jason') : T('Lucia')}
        sub=${nameOf(catalog.data?.items?.find(i => i.id === x.item) || {id: x.item})}
        desc=${T('Click to drop this pick.')}>
        <${Button} variant="small" onClick=${() => s.setters.toggleItem(x.owner, x.item)}>${T('Drop')}<//>
      <//>`)}
    <//>` : null}
    ${view3d ? html`<${View3D}
      who=${view3d.who} item=${view3d.item}
      title=${nameOf(view3d.item)}
      sub=${[variantOf(view3d.item), sentence(view3d.item.cat)].filter(Boolean).join(' \u00b7 ')}
      base=${thumbs.base}
      onClose=${() => setView3d(null)} />` : null}
  <//>`;
}
