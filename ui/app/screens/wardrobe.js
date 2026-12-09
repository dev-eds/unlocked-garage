// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
import { useEffect, useMemo, useState } from './../html.js';
import { html } from './../html.js';
import { useStore, useResource } from './../store.js';
import { Button, Group, Loading, Row, Section, Select, TextField, Toggle } from './../components.js';
import { T, num, sentence } from './../lib.js';

const CATS = [
  ['', 'Everything'], ['tops', 'Tops'], ['bottoms', 'Bottoms'], ['shoes', 'Shoes'], ['underwear', 'Underwear'],
  ['hats', 'Hats'], ['glasses', 'Glasses'], ['jewellery', 'Jewellery'], ['bags', 'Bags'], ['cosmetics', 'Makeup'],
  ['hair', 'Hair'], ['piercings', 'Piercings'], ['tattoos', 'Tattoos'], ['gear', 'Gear'], ['weapons', 'Weapons'],
  ['phone', 'Phone'], ['other', 'Other'],
];
// the colour a swatch shows, from the game's colour name ("Pale Blue", "Dark Gray Heathe")
const COLOUR_HEX = {
  'off white': '#efe9dc', 'pale blue': '#aac6e6', 'light blue': '#9fd0ea', 'dark blue': '#243a6e',
  'dark gray': '#4a4a52', 'light gray': '#c9c9d1', 'dark grey': '#4a4a52', 'light grey': '#c9c9d1',
  'dark green': '#245a38', 'dark red': '#7d2020', 'dark brown': '#4a3220', 'dark pink': '#b25a7f',
  white: '#f2efe6', black: '#17161c', gray: '#8b8b93', grey: '#8b8b93', silver: '#c0c0c8',
  blue: '#3d6fd0', navy: '#20325e', red: '#c23a3a', green: '#3f8f5a', pink: '#e59ab8', purple: '#7b4fa0',
  yellow: '#e8cf4a', orange: '#e08a3c', brown: '#6b4a30', tan: '#c9a87c', beige: '#d9c9a8', gold: '#c9a13b',
  olive: '#6b6b2f', teal: '#2f7f80', cyan: '#54c8d8', maroon: '#5e1f2a', cream: '#efe3c2',
  burgundy: '#6d1f2e', apricot: '#e8b27a', peach: '#f0b58f', mint: '#a9d8bd', lavender: '#b9a6d8',
  violet: '#7d5bb5', khaki: '#b5a878', camel: '#c19a6b', charcoal: '#3a3a42', ivory: '#f3ecd8',
  wine: '#5a1e33', rose: '#d98a9a', coral: '#e5786a', turquoise: '#40b7b0', indigo: '#3b3f8f',
  mustard: '#c9a227', lime: '#9ec53a', sand: '#d8c39a', chocolate: '#4b2e1f',
};
const swatchColour = name => {
  const c = String(name || '').trim().toLowerCase();
  if (!c) return '#8b8b93';
  if (COLOUR_HEX[c]) return COLOUR_HEX[c];
  for (const word of Object.keys(COLOUR_HEX).sort((a, b) => b.length - a.length)) if (c.includes(word)) return COLOUR_HEX[word];
  let h = 0;
  for (let i = 0; i < c.length; i++) h = (h * 33 ^ c.charCodeAt(i)) >>> 0;
  return `hsl(${h % 360} 45% 58%)`;
};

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
  const [colour, setColour] = useState({});            // family key -> the variant (colour) shown and added
  const char = items.data?.characters?.find(x => x.key === who);
  const have = useMemo(() => new Set(char?.have || []), [char]);
  const picked = s.draft.items || [];
  const pickedIds = useMemo(() => new Set(picked.filter(x => x.owner === who).map(x => x.item)), [picked, who]);
  const list = useMemo(() => {
    const all = catalog.data?.items || [];
    const words = q.trim().toLowerCase().split(/\s+/).filter(Boolean);
    const wear = it => !it.c || it.c === 'LJ' || (who === 'lucia' ? it.c === 'L' : it.c === 'J');
    return all.filter(it => {
      if (!wear(it)) return false;
      if (cat && it.cat !== cat) return false;
      if (!include && (it.tg || []).some(t => t === 'story' || t === 'watch')) return false;
      if (have.has(it.id) || pickedIds.has(it.id)) return false;
      if (!words.length) return true;
      const g = names.get(it.id);
      const hay = [it.t, it.k, it.cat, ...(it.tg || []), g?.readable, g?.label].filter(Boolean).join(' ').toLowerCase();
      return words.every(w => hay.includes(w));
    });
  }, [catalog.data, cat, q, include, have, pickedIds, names, who]);
  const addAll = () => {
    if (!char) return;
    const free = Math.max(0, (items.data?.itemMax || 4096) - (char.items || 0));
    const wear = it => it.c === 'LJ' || (who === 'lucia' ? it.c === 'L' : it.c === 'J');
    const eligible = list.filter(it => wear(it) && ['tops', 'bottoms', 'shoes', 'underwear', 'hats', 'glasses', 'jewellery', 'bags', 'cosmetics', 'piercings', 'other'].includes(it.cat));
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
  const describe = it => (tagText(it) || T('Added the way research saves write it.')) + ' ' + T('Nothing is worn or fitted; do that in the game.');
  // a garment (and its 3D model) as the page's detail, when a row or one of its colours is clicked; an item without a
  // model says so in the pane
  const modelDetail = (f, it) => ({title: f.name, text: describe(it), tag: tagOf(it),
    ...(thumbs.base ? {model: {who: charOf(it), item: it, base: thumbs.base}} : {})});
  const showFamily = (f, it) => { s.setRowActive(f.key); s.showDetail(modelDetail(f, it)); };
  // the game's garment without its colour and style: variants of one garment are one row with their colours
  const baseNameOf = it => {
    const g = names.get(it.id);
    const full = (g?.readable || '').replace(/,\s*style\s.*$/i, '');
    return full.replace(/\s*\([^)]*\)\s*$/, '').trim();
  };
  const styleOf = it => {
    const g = names.get(it.id);
    return (g?.readable || '').match(/, (style\s.*)$/i)?.[1] || '';
  };
  const colourOf = it => {
    const g = names.get(it.id);
    const full = g?.readable || '';
    return (full.match(/\(([^)]*)\)/)?.[1] || '').trim();
  };
  const familyKey = it => {
    const base = baseNameOf(it), g = names.get(it.id);
    return base ? `${base}|${g?.type || ''}|${it.cat}|${it.c || ''}` : `id:${it.id}`;
  };
  // the character a catalogue entry is for: the assets and the wardrobe keep them apart
  const charOf = it => it.c === 'J' ? 'jason' : it.c === 'L' ? 'lucia' : who;
  const charLabel = it => it.c === 'J' ? T('Jason') : it.c === 'L' ? T('Lucia') : '';
  const families = useMemo(() => {
    const out = [], at = new Map();
    for (const it of list) {
      const key = familyKey(it);
      let f = at.get(key);
      if (!f) { f = {key, name: baseNameOf(it) || nameOf(it), variants: []}; at.set(key, f); out.push(f); }
      f.variants.push(it);
    }
    return out;
  }, [list, names]);
  const selectedOf = f => f.variants.find(v => v.id === colour[f.key]) || f.variants[0];
  const picOf = it => {
    const c = charOf(it), set = thumbs.sets[c];
    if (!thumbs.base || !set?.has(it.id)) return null;
    return html`<img className="sg-row-pic" src=${new URL(`thumbs/${c}/${it.id}.webp`, thumbs.base).href}
      alt="" loading="lazy" decoding="async" crossorigin="anonymous"
      onError=${e => { e.currentTarget.style.visibility = 'hidden'; }} />`;
  };
  return html`<${Section} title="WARDROBE AND GEAR" blurb="Add clothing in every colour, makeup, hair, tattoos, phone cases and mods, weapons and parts to Lucia or Jason. Nothing is worn or fitted: do that in the game."
    actions=${html`<${Button} variant="small" onClick=${addAll} disabled=${!list.length || !char}>${T('Add all shown')}<//>`}>
    <${Group} title=${T('PICK A CHARACTER')}>
      <${Row} label=${T('Character')} desc=${T('The catalogue shows this character\u2019s items, and items they are added to. Nothing already owned is added again.')}>
        <${Select} value=${who} onChange=${setWho} width=${180}>
          <option value="lucia">${T('Lucia')}</option><option value="jason">${T('Jason')}</option>
        <//>
      <//>
      <${Row} label=${T('Items this character owns')} desc=${T('The save keeps this many inventory entries. A character can hold up to ' + num(items.data?.itemMax || 5328) + ' entries; ' + num(items.data?.itemLimit || 4095) + ' is the usual size.')}
        value=${char ? `${num(char.items)}${items.data?.itemMax ? ' / ' + num(items.data.itemMax) : ''}` : ''} />
    <//>
    <${Group} title=${T('CATALOGUE')}>
      <${Row} label=${T('Category')} desc=${T('Only show one kind of item.')}>
        <${Select} value=${cat} onChange=${v => { setCat(v); setLimit(80); }} width=${190}>
          ${CATS.map(([k, label]) => html`<option value=${k}>${T(label)}</option>`)}
        <//>
      <//>
      <${Row} label=${T('Include story items and watches')} desc=${T('A mission can get stuck when its outfit is already owned. Gang hideouts hand out luxury watches, and owning one first may stop a hideout\u2019s watch counting as picked up.')}>
        <${Toggle} on=${include} onChange=${setInclude} label=${T('Include story items and watches')}/>
      <//>
      <${Row} label=${T('Items found')} desc=${T('Only items this character does not own and has not picked are shown. Colours of one garment share a row.')} value=${num(families.length)} />
      <${Row} label=${T('Search')} desc=${T('Type a name, a kind or a category. Plurals and accents are forgiven.')}>
        <${TextField} value=${q} onChange=${v => { setQ(v); setLimit(80); }} placeholder=${T('Search clothes and gear')} width=${220}/>
      <//>
    <//>
    ${items.error || catalog.error ? html`<p className="sg-error">${(items.error || catalog.error).message}</p>` : null}
    ${items.loading || catalog.loading ? html`<${Loading}/>` : null}
    ${list.length ? html`<${Group} title=${(who === 'lucia' ? 'LUCIA' : 'JASON') + ' \u00b7 ' + T('ADD ITEMS')}>
      ${families.slice(0, limit).map(f => {
        const it = selectedOf(f), variant = colourOf(it) || variantOf(it);
        const pics = f.variants.length > 1 ? html`<span className="sg-swatches" role="group" aria-label=${T('Colours')}>
          ${f.variants.map(v => html`<button key=${v.id} type="button" className=${'sg-swatch' + (v.id === it.id ? ' is-on' : '')}
            style=${{'--sw': swatchColour(colourOf(v) || variantOf(v))}}
            title=${[colourOf(v), styleOf(v)].filter(Boolean).join(', ') || nameOf(v)}
            aria-label=${[colourOf(v), styleOf(v)].filter(Boolean).join(', ') || nameOf(v)} aria-pressed=${v.id === it.id}
            onClick=${e => { e.stopPropagation(); setColour(c => ({...c, [f.key]: v.id})); showFamily(f, v); }}></button>`)}
        </span>` : null;
        return html`<${Row} key=${f.key} id=${f.key} leading=${picOf(it)} label=${f.name}
          sub=${[variant, sentence(it.cat), f.variants.length > 1 ? `${num(f.variants.length)} ${T('colours')}` : ''].filter(Boolean).join(' \u00b7 ')}
          desc=${describe(it)} tag=${tagOf(it)}
          onActivate=${() => modelDetail(f, it)} onClick=${() => showFamily(f, it)}>
          ${pics}
          <${Button} variant="small primary" onClick=${e => { e.stopPropagation(); s.setters.toggleItem(charOf(it), it.id); }}>${picked.some(x => x.owner === charOf(it) && x.item === it.id) ? T('Picked') : T('Add')}<//>
        <//>`;
      })}
      ${families.length > limit ? html`<${Row} label=${T('Show more')} value=${num(families.length - limit) + ' ' + T('more')}>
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
  <//>`;
}
