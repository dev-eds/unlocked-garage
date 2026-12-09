// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
import { Fragment, html } from './../html.js';
import { useStore, useResource } from './../store.js';
import { Button, Group, Loading, Row, Section, Toggle } from './../components.js';
import { T, nf, nf2, sentence } from './../lib.js';

// How a checklist line is completed: [kind, feature, line key].
const PICK = {
  bankjobs: ['rob', 'robberies', 'bankjobs'], paydayloans: ['rob', 'robberies', 'paydayloans'],
  smashngrabs: ['rob', 'robberies', 'smashngrabs'], stickups: ['rob', 'robberies', 'stickups'],
  vaults: ['rob', 'robberies', 'vaults'], narcotics: ['fenc', 'fencing', 'narcotics'],
  jewelry: ['fenc', 'fencing', 'jewelry'], markedbills: ['fenc', 'fencing', 'markedbills'],
  vehiclesfenced: ['fenc', 'fencing', 'vehicles'],
  cardsets: ['coll', 'collectibles', 'cards'], magazines: ['coll', 'collectibles', 'magazines'],
  styles: ['coll', 'collectibles', 'watches'],
  meditation: ['feat', 'activities', 'meditation'], hoops: ['feat', 'hoops', 'hoops'],
  vehicles: ['feat', 'vehicles', 'vehicles'], challenges: ['feat', 'challenges', 'challenges'],
  animals: ['comp', 'compendium', 'animals'], weapons: ['comp', 'compendium', 'weapons'], stunts: ['stunts'],
  races: ['act', 'activities2', 'races'], racechallenges: ['act', 'activities2', 'racechallenges'],
  shootingranges: ['act', 'activities2', 'shootingranges'], videogames: ['act', 'activities2', 'videogames'],
  pool: ['act', 'activities2', 'pool'], minigolf: ['act', 'activities2', 'minigolf'],
  drones: ['act', 'activities2', 'drones'], bret: ['act', 'activities2', 'bret'],
  waink: ['coll', 'collectibles', 'scantargets'], underwater: ['coll', 'collectibles', 'scantargets'],
  kenton: ['coll', 'collectibles', 'kenton'],
  flamingos_or_playlists_1: ['coll', 'collectibles', 'flamingoplaylists'],
  flamingos_or_playlists_2: ['coll', 'collectibles', 'flamingoplaylists'],
  optionaltasks: ['cnt', 'tasks'], gangs: ['cnt', 'gangs'],
};
const EXP_LINES = new Set(['bret', 'waink', 'underwater', 'kenton', 'flamingos_or_playlists_1',
  'flamingos_or_playlists_2', 'optionaltasks', 'gangs']);
const EXP_COLL = new Set(['bookswaps', 'magazinestyles', 'flamingos', 'scantargets', 'unidentified', 'kenton', 'extras', 'flamingoplaylists']);
const FEAT = {
  discovery: {categories: 'all'}, gyms: {gyms: 'all'},
  activities: {spots: 'all', character: 'lucia'},
  hoops: {hoops: 'all', scored: true, county_counters: 'update', map: 'complete'},
  vehicles: {count: 'min'}, challenges: {categories: 'all'},
};
const TESTED_LINES = new Set(['bankjobs', 'paydayloans', 'smashngrabs', 'stickups', 'vaults', 'narcotics', 'jewelry',
  'markedbills', 'vehiclesfenced', 'cardsets', 'magazines', 'meditation', 'styles', 'races', 'racechallenges',
  'shootingranges', 'videogames', 'pool', 'minigolf', 'hoops', 'drones', 'stunts', 'challenges', 'bret', 'vehicles',
  'weapons', 'animals']);

const isFull = l => l.done || (l.percent ?? 0) >= 100;

export function pickedIn(c, key) {
  const p = PICK[key];
  if (!p) return false;
  const [kind, feat, line] = p;
  if (kind === 'stunts') return !!c.stunts;
  if (kind === 'rob' || kind === 'fenc') return (c[feat]?.lines || []).includes(line);
  if (kind === 'act') return (c.activities2?.lines || []).includes(line);
  if (kind === 'comp') return (c.compendium?.groups || []).includes(line);
  if (kind === 'cnt') return !!c[feat];
  if (kind === 'feat') return !!c[feat];
  if (kind === 'coll') {
    if (key === 'cardsets') return c.collectibles?.cards === 'sets_but_one';
    return (c.collectibles?.categories || []).includes(line);
  }
  return false;
}

export function setPick(c, key, on) {
  const p = PICK[key];
  if (!p) return c;
  const [kind, feat, line] = p;
  if (kind === 'stunts') {
    if (on) c.stunts = {groups: ['jumps', 'base', 'bridges']};
    else delete c.stunts;
    return c;
  }
  if (kind === 'rob' || kind === 'fenc') {
    const cur = new Set(c[feat]?.lines || []);
    if (on) cur.add(line); else cur.delete(line);
    if (cur.size) c[feat] = {...c[feat], lines: [...cur], ...(feat === 'robberies' ? {vaults: 'large'} : {character: 'lucia'})};
    else delete c[feat];
    return c;
  }
  if (kind === 'act') {
    const cur = new Set(c.activities2?.lines || []);
    if (on) cur.add(line); else cur.delete(line);
    if (cur.size) c.activities2 = {lines: [...cur], unverified_ok: true};
    else delete c.activities2;
    return c;
  }
  if (kind === 'comp') {
    const cur = new Set(c.compendium?.groups || []);
    if (on) cur.add(line); else cur.delete(line);
    if (cur.size) c.compendium = {groups: [...cur]};
    else delete c.compendium;
    return c;
  }
  if (kind === 'cnt') {
    if (on) c[feat] = {counter_only: true, ...(feat === 'gangs' ? {experimental: true} : {})};
    else delete c[feat];
    return c;
  }
  if (kind === 'feat') {
    if (on) c[feat] = {...FEAT[feat]}; else delete c[feat];
    return c;
  }
  if (kind === 'coll') {
    const sets = key === 'cardsets';
    const cur = new Set(c.collectibles?.categories || []);
    if (sets) {
      if (on) cur.add('cards'); else { cur.delete('cards'); delete c.collectibles?.cards; }
    } else if (on) cur.add(line); else cur.delete(line);
    const keep = c.collectibles || {};
    if (!cur.size && !keep.repair?.length) { delete c.collectibles; return c; }
    const exp = [...cur].filter(k => EXP_COLL.has(k));
    if (sets) exp.push('cardsets');
    c.collectibles = {
      categories: [...cur], card_items: 'skip', watch_items: 'skip',
      ...(sets ? {cards: 'sets_but_one'} : {}),
      ...(exp.length ? {experimental: exp} : {}),
    };
    return c;
  }
  return c;
}

export function CompletionScreen() {
  const s = useStore();
  const file = s.slot ? encodeURIComponent(s.slot) : '';
  const {data: C, loading, error} = useResource('completion', '/api/completion?file=' + file);
  const c = s.draft.completion || {};
  const lines = C?.checklist?.lines || [];
  const overall = C?.checklist?.overall;
  const sections = [];
  for (const l of lines) {
    const name = l.section || T('OTHER');
    if (!sections.includes(name)) sections.push(name);
  }
  const picked = key => pickedIn(c, key);
  const toggle = (l, on) => s.setters.updateCompletion(cur => setPick(cur, l.key, on));
  const safe = lines.filter(l => !isFull(l) && PICK[l.key] && (!EXP_LINES.has(l.key) || s.exp));
  const completeSafe = () => {
    s.setters.updateCompletion(cur => {
      let next = cur;
      for (const l of safe) next = setPick(next, l.key, true);
      return next;
    });
    s.say(`${safe.length} checklist lines picked. Save edits to apply them.`, 'good');
  };
  const clear = () => {
    s.setters.updateCompletion(() => ({}));
    s.say('Completion picks cleared.');
  };
  const count = lines.filter(l => picked(l.key)).length;
  return html`<${Section} title="COMPLETION" blurb="The game\u2019s 100% checklist, line by line. Each pick marks things found and completed the way the game records them, then works the figure out again."
    actions=${html`<${Fragment}>
      <${Button} variant="primary small" onClick=${completeSafe} disabled=${!safe.length || s.busy}>${T('Complete everything safe')}<//>
      ${count ? html`<${Button} variant="small" onClick=${clear}>${T('Clear picks')}<//>` : null}
    <//>`}>
    ${error ? html`<p className="sg-error">${error.message}</p>` : null}
    ${loading ? html`<${Loading}/>` : null}
    ${C ? html`<${Fragment}>
      <${Group} title=${T('PROGRESS')}>
        <${Row} label=${T('100% completion now')} desc=${T('The figure the game\u2019s own Progress screen reads. The game shows the figure about one point higher than the checklist works it out here.')}
          value=${overall ? nf2.format(overall.computed ?? overall.stored ?? 0) + '%' : '\u2014'} tag="tested" />
        <${Row} label=${T('Lines picked')} desc=${T('Picked lines are applied when you save edits. Prize money, rewards and trophies are not given.')}
          value=${nf.format(count)} tag=${count ? 'caution' : null} />
        <${Row} label=${T('Experimental picks')} desc=${T('Turn this on to pick the lines only the 100% reference saves show: bulk collectible tables and counter-only optional tasks and gang operations.')} tag="experimental">
          <${Toggle} on=${s.exp} onChange=${s.setExp} label=${T('Experimental picks')}/>
        <//>
      ${sections.map(sec => {
        const list = lines.filter(l => (l.section || T('OTHER')) === sec);
        return html`<${Group} key=${sec} title=${sec}>
          ${list.map(l => {
            const p = PICK[l.key];
            const full = isFull(l);
            const on = picked(l.key);
            const exp = EXP_LINES.has(l.key);
            const tag = exp ? 'experimental' : TESTED_LINES.has(l.key) ? (full ? 'tested' : null) : 'caution';
            const val = l.unit === 'percent' ? nf2.format(l.percent ?? l.value ?? 0) + '%'
              : l.of != null ? `${nf.format(l.value ?? 0)} / ${nf.format(l.of)}` : nf.format(l.value ?? 0);
            const why = !p ? T('Play this one in the game: the save does not hold enough to record it from here.')
              : exp && !s.exp ? T('This is an experiment. Turn on Experimental picks to pick it.')
              : full ? T('This line is already done in the save.')
              : '';
            return html`<${Row} key=${l.key} label=${sentence(l.label)} desc=${why || T('Marks this line found and completed the way the game records it, updates its counters, and works the 100% figure out again.')}
              value=${val} tag=${tag}>
              ${full ? html`<span className="sg-done">${T('Done')}</span>`
                : p && (!exp || s.exp) ? html`<${Button} variant=${'small pick' + (on ? ' on' : '')} onClick=${() => toggle(l, !on)}>${on ? T('Picked') : exp ? T('Try it') : T('Complete')}<//>`
                : html`<span className="sg-muted">${T('Play it')}</span>`}
            <//>`;
          })}
        <//>`;
      })}
    <//>` : null}
  <//>`;
}
