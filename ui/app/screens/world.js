// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
import { Fragment, html } from './../html.js';
import { useStore, useResource } from './../store.js';
import { Group, Loading, NumberField, Row, Section, Select, Slider, Toggle } from './../components.js';
import { T, nf, num } from './../lib.js';

const LEVEL_LABEL = {muscle: 'Strength', cardio: 'Cardio', focus: 'Focus'};
const CAP_LABEL = {healthmax: 'Health bar', staminamax: 'Stamina bar', meleestaminamax: 'Melee stamina bar', specialabilitymax: 'Focus bar'};

export function WorldScreen() {
  const s = useStore();
  const file = s.slot ? encodeURIComponent(s.slot) : '';
  const {data: W, loading, error} = useResource('world', '/api/world?file=' + file);
  const d = s.draft.world;
  const put = fn => s.setters.updateWorld(fn);
  const clock = W?.clock || {};
  const time = d.time ? {...clock, ...d.time} : clock;
  const health = d.health ?? W?.health ?? 0;
  const armour = d.armour !== undefined ? d.armour === 'full' : (W?.armourMax > 0 && W?.armour >= W?.armourMax);
  const chars = W?.player?.characters || [];
  const levels = W?.levels?.characters || [];
  const growth = W?.growth?.characters || [];
  const fog = W?.fog;
  const leave = typeof d.fog === 'object' && d.fog?.leave ? d.fog.leave : fog?.leaveDefault || '';

  const charVal = (who, key, base) => {
    const x = d[who]?.[key];
    return x !== undefined ? x : base;
  };
  const levelVal = (who, key, base) => d.levels?.[who]?.[key] !== undefined ? d.levels[who][key] : base;
  const capVal = (who, key, base) => d.growth?.[who]?.[key] !== undefined ? d.growth[who][key] : base;
  const setWho = (who, patch) => put(w => {
    const ch = {...(w[who] || {})};
    for (const [k, v] of Object.entries(patch)) {
      if (v === undefined) delete ch[k]; else ch[k] = v;
    }
    const next = {...w};
    if (Object.keys(ch).length) next[who] = ch; else delete next[who];
    return next;
  });
  const setLevel = (who, key, v) => put(w => ({...w, levels: {...(w.levels || {}), [who]: {...(w.levels?.[who] || {}), [key]: v}}}));
  const setCap = (who, key, v) => put(w => ({...w, growth: {...(w.growth || {}), [who]: {...(w.growth?.[who] || {}), [key]: v}}}));
  const setFog = on => put(w => {
    if (on) return {...w, fog: 'known'};
    const next = {...w};
    delete next.fog;
    return next;
  });
  const setLeave = key => put(w => {
    if (!key) { const next = {...w}; delete next.fog; return next; }
    return {...w, fog: {leave: key}};
  });

  return html`<${Section} title="WORLD" blurb="The time of day, health and armour, the map reveal, relationship and skills. Values are checked against the story\u2019s own limits before anything is written.">
    ${error ? html`<p className="sg-error">${error.message}</p>` : null}
    ${loading ? html`<${Loading}/>` : null}
    ${W ? html`<${Fragment}>
      <${Group} title=${T('TIME AND HEALTH')}>
        <${Row} label=${T('Time of day')} desc=${T('The date stays the same. The game reads the clock when the save loads.')} tag="tested">
          <${NumberField} value=${time.hour ?? 0} min=${0} max=${23} width=${58} onChange=${v => put(w => ({...w, time: {hour: v, minute: time.minute ?? 0}}))} />
          <span className="sg-colon">:</span>
          <${NumberField} value=${time.minute ?? 0} min=${0} max=${59} width=${58} onChange=${v => put(w => ({...w, time: {hour: time.hour ?? 0, minute: v}}))} />
        <//>
        <${Row} label=${T('Health')} desc=${T('Up to 250, the game\u2019s overpowered maximum. The health bar is set under the character.')} tag="tested">
          <${NumberField} value=${health} min=${1} max=${W.healthMax || 250} width=${90} onChange=${v => put(w => ({...w, health: v}))} />
        <//>
        <${Row} label=${T('Full armour')} desc=${T('Fills every armour part of both characters up to its maximum. The game shows armour only while the vest is worn.')} tag="tested">
          <${Toggle} on=${!!armour} onChange=${on => put(w => {
            const n = {...w};
            if (on) n.armour = 'full'; else delete n.armour;
            return n;
          })} label=${T('Full armour')}/>
        <//>
      <//>
      ${chars.map(c => {
        const lv = levels.find(x => x.key === c.key);
        const gr = growth.find(x => x.key === c.key);
        const prof = charVal(c.key, 'profile', c.profile);
        return html`<${Group} key=${c.key} title=${(c.name || c.key).toUpperCase()}>
          <${Row} label=${T('Special meter')} desc=${T('Fills the character\u2019s special meter to 100.')} tag="caution">
            <${Toggle} on=${charVal(c.key, 'meter', c.meter) === 'full' || charVal(c.key, 'meter', c.meter) >= (W.player?.meterFull || 100)}
              onChange=${on => setWho(c.key, {meter: on ? 'full' : undefined})} label=${T('Special meter')}/>
          <//>
          <${Row} label=${T('Skills')} desc=${T('Raises the eight skill slots to this value, from 1 to 99. It only ever raises them.')} tag="experimental">
            <${NumberField} value=${charVal(c.key, 'skills', c.skills?.[0] ?? 1)} min=${W.player?.skillMin || 1} max=${W.player?.skillMax || 99}
              width=${80} onChange=${v => setWho(c.key, {skills: v})} />
          <//>
          <${Row} label=${T('Criminal profile')} desc=${T('The score the game shows as Professional or Hardened. Lucia\u2019s may stay where the story holds it.')} tag=${W.player?.risk?.profile?.[c.key]}>
            <${Select} value=${d[c.key]?.profile !== undefined ? String(d[c.key].profile) : ''} onChange=${v => setWho(c.key, {profile: v === '' ? undefined : Number(v)})} width=${150}>
              <option value="">${T('As it is')}</option>
              ${(W.player?.profiles || []).map(p => html`<option value=${String(p.value)}>${T(p.name)}</option>`)}
            <//>
          <//>
          <${Row} label=${T('Vest armour')} desc=${T('Gives the vest the character owns its 150 armour. The game shows it only while the vest is worn.')} tag="experimental">
            <${Toggle} on=${!!charVal(c.key, 'vest', c.vest?.state === 'worn')} onChange=${on => setWho(c.key, {vest: on || undefined})} label=${T('Vest armour')}/>
          <//>
          ${lv ? html`<${Group} title=${T('LEVELS')}>
            ${['muscle', 'cardio', 'focus'].map(k => html`<${Row} key=${k} label=${T(LEVEL_LABEL[k])}
              desc=${T('Counted from 0, as the save keeps it. The game shows it from 1.')}>
              <${NumberField} value=${levelVal(c.key, k, lv.levels?.[k]?.value ?? 0)} min=${0}
                max=${lv.levels?.[k]?.max ?? 3} width=${72} onChange=${v => setLevel(c.key, k, v)} />
            <//>`)}
          <//>` : null}
          ${gr ? html`<${Group} title=${T('CAPACITY BARS')}>
            ${Object.keys(gr.capacities || {}).map(k => html`<${Row} key=${k} label=${T(CAP_LABEL[k] || k)}
              desc=${T('The length of the bar, not the level. All four copies in the save are set alike.')} tag="tested">
              <${Slider} value=${capVal(c.key, k, gr.capacities[k]?.value ?? 0)} min=${0} max=${gr.capacities[k]?.max || 100}
                width=${150} onChange=${v => setCap(c.key, k, v)} />
              <span className="sg-numtext">${num(capVal(c.key, k, gr.capacities[k]?.value ?? 0))}</span>
            <//>`)}
          <//>` : null}
        <//>`;
      })}
      ${W.player?.relationship ? html`<${Group} title=${T('RELATIONSHIP')}>
        <${Row} label=${T('Lucia and Jason')} desc=${T('Within the range the story allows at this point. Its level is not changed.')} tag="tested">
          <${Slider} value=${d.relationship ?? W.player.relationship.value} min=${W.player.relationship.lowerCap ?? 0}
            max=${W.player.relationship.cap ?? 100} width=${180} onChange=${v => put(w => ({...w, relationship: v}))} />
          <span className="sg-numtext">${num(d.relationship ?? W.player.relationship.value)}</span>
        <//>
      <//>` : null}
      ${fog ? html`<${Group} title=${T('MAP')}>
        <${Row} label=${T('Reveal the map')} desc=${T('Clears the fog of war from every region Unlocked Garage knows and marks the 52 named regions visited. On a save with every named region revealed, leaving one is not offered.')} tag="tested">
          <${Toggle} on=${d.fog === 'known'} onChange=${setFog} label=${T('Reveal the map')}/>
        <//>
        ${fog.namedRegions?.length ? html`<${Row} label=${T('Leave one region to discover')} desc=${T('Leave a named region the save has not visited yet so you can uncover it in the game for The Goodtime State trophy.')} tag="tested">
          <${Select} value=${leave} onChange=${setLeave} width=${220}>
            <option value="">${T('Reveal all')}</option>
            ${fog.namedRegions.filter(r => !r.visited && !r.revealed).map(r => html`<option value=${r.key}>${r.name}</option>`)}
          <//>
        <//>` : null}
        <${Row} label=${T('Regions revealed')} desc=${T('How many of the 889 map regions are already on the map.')} value=${`${num(fog.regions?.named ?? 0)} / ${num(fog.knownNamed ?? 0)}`} />
      <//>` : null}
    <//>` : null}
  <//>`;
}
