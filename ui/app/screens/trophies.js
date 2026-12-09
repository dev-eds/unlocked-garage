// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
import { Fragment, html } from './../html.js';
import { useStore, useResource } from './../store.js';
import { Button, Group, Loading, Row, Section, Toggle } from './../components.js';
import { T, num } from './../lib.js';
import { pickedIn, setPick } from './completion.js';

const GRADE = {platinum: 'Platinum', gold: 'Gold', silver: 'Silver', bronze: 'Bronze'};

export function TrophiesScreen() {
  const s = useStore();
  const file = s.slot ? encodeURIComponent(s.slot) : '';
  const {data, loading, error} = useResource('trophies', '/api/trophies?file=' + file);
  const c = s.draft.completion || {};
  const st = s.draft.stats || {};
  const levels = s.draft.world?.levels;
  const picked = t => {
    if (!t.plan) return false;
    let any = false;
    const lines = (t.plan.lines || []).every(k => { any = true; return pickedIn(c, k); });
    const fog = !t.plan.fog || (any = true, (s.draft.world?.fog === 'known'));
    const lv = !t.plan.levels || (any = true, Object.entries(t.plan.levels).every(([who, a]) => Object.entries(a).every(([k, v]) => (levels?.[who]?.[k] ?? null) === v)));
    const stunts = !t.plan.stunts || (any = true, !!c.stunts);
    return any && lines && fog && lv && stunts;
  };
  const setTrophy = (t, on) => {
    if (!t.plan || !t.settable) return;
    if (t.plan.lines?.length) s.setters.updateCompletion(cur => {
      let next = cur;
      for (const k of t.plan.lines) next = setPick(next, k, on);
      return next;
    });
    if (t.plan.stunts) s.setters.updateCompletion(cur => {
      const next = {...cur};
      if (on) next.stunts = {groups: ['jumps', 'base', 'bridges']}; else delete next.stunts;
      return next;
    });
    if (t.plan.fog) s.setters.updateWorld(w => {
      const next = {...w};
      if (on) next.fog = 'known'; else delete next.fog;
      return next;
    });
    if (t.plan.levels) s.setters.updateWorld(w => {
      const next = {...w};
      const lv = {...(next.levels || {})};
      for (const [who, a] of Object.entries(t.plan.levels)) {
        lv[who] = {...(lv[who] || {})};
        for (const [k, v] of Object.entries(a)) {
          if (on) lv[who][k] = v; else delete lv[who][k];
        }
        if (!Object.keys(lv[who]).length) delete lv[who];
      }
      if (Object.keys(lv).length) next.levels = lv; else delete next.levels;
      return next;
    });
    s.say((on ? T('Picked') : T('Unpicked')) + ' ' + t.name + '. ' + T('Save edits to apply it.'), 'good');
  };
  const awards = data?.awards;
  const awardOn = !!c.awards;
  const toggleAwards = on => s.setters.updateCompletion(cur => {
    const next = {...cur};
    if (on) next.awards = {awards: 'all'}; else delete next.awards;
    return next;
  });
  return html`<${Section} title="TROPHIES" blurb="The PS5 trophies themselves are not editable. Set the save progress behind them, and mark the profile awards a 100% completion save holds complete.">
    ${error ? html`<p className="sg-error">${error.message}</p>` : null}
    ${loading ? html`<${Loading}/>` : null}
    ${data ? html`<${Fragment}>
      <${Group} title=${T('PROGRESS')}>
        <${Row} label=${T('Trophies this save can move')} desc=${T('The game decides whether to award a trophy. This only sets the save progress behind it, and the trophy pops the next time the game checks.')}
          value=${`${num(data.summary?.settableDone ?? 0)} / ${num(data.summary?.settable ?? 0)}`} tag="tested" />
        <${Row} label=${T('100% completion')} desc=${T('The figure the game\u2019s Progress screen reads.')} value=${data.overall ? (data.overall.computed ?? 0).toFixed(2) + '%' : ''} />
      <//>
      <${Group} title=${T('PROFILE AWARDS')}>
        <${Row} label=${T('Mark every profile award done')} desc=${T('The 54 profile-wide awards a 100% completion save holds complete. They follow the console profile, not the save, so they may not carry to another account.')}
          value=${awards ? `${num(awards.done)} / ${num(awards.of)}` : ''} tag="experimental">
          <${Toggle} on=${awardOn} onChange=${toggleAwards} label=${T('Mark every profile award done')}/>
        <//>
      <//>
      <${Group} title=${T('TROPHIES')}>
        ${(data.trophies || []).map(t => {
          const on = picked(t);
          const done = t.state === 'done' && !on;
          return html`<${Row} key=${t.id} label=${t.name} sub=${[GRADE[t.grade] || t.grade, t.req].filter(Boolean).join(' \u00b7 ')}
            desc=${t.settable ? T('Set the save progress behind this trophy. The game decides whether to award it.') : (t.reason === 'story' ? T('Story trophy: play the story.') : T('This trophy cannot be set from the save.'))}
            value=${t.detail ? `${num(t.detail.value)} / ${num(t.detail.of)}` : done ? T('Done') : ''}
            tag=${t.settable ? (t.tested ? 'tested' : 'caution') : null}>
            ${t.settable ? html`<${Button} variant=${'small' + (on ? ' primary' : '')} onClick=${() => setTrophy(t, !on)} disabled=${done}>
              ${on ? T('Picked') : T('Set')}<//>` : html`<span className="sg-muted">${t.reason === 'platinum' ? T('All') : T('Play')}</span>`}
          <//>`;
        })}
      <//>
    <//>` : null}
  <//>`;
}
