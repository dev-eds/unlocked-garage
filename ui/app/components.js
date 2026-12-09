// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// The PS5-style settings shell: category tabs, a list of rows, a detail pane, and button prompts.
import { createElement, Fragment, useEffect, useMemo, useRef, useState } from './html.js';
import { html } from './html.js';
import { useStore } from './store.js';
import { SECTION_META, STEPS, EDIT_TABS } from './meta.js';
import { Detail3D, DetailCar3D, QualitySelect } from './view3d.js';
import { T, nf, riskText, riskTone, sentence } from './lib.js';

const HEAD = s => T(sentence(String(s)));

export function Icon({name, flip, className = ''}) {
  return html`<svg className=${'sg-icon ' + (flip ? 'is-flip ' : '') + className} aria-hidden="true" focusable="false"><use href=${'#i-' + name}/></svg>`;
}

export function RiskTag({risk, children}) {
  if (!risk && !children) return null;
  return html`<span className=${'sg-tag ' + riskTone(risk)}>${children || T(riskText(risk))}</span>`;
}

export function Button({children, onClick, variant = '', disabled, type = 'button', title, wide}) {
  return html`<button type=${type} className=${'sg-btn ' + variant + (wide ? ' wide' : '')} onClick=${onClick}
    disabled=${!!disabled} title=${title || ''}>${children}</button>`;
}

export function Empty({children}) {
  return html`<p className="sg-empty">${children}</p>`;
}

export function Loading({children}) {
  return html`<div className="sg-loading"><span className="sg-spinner" aria-hidden="true"></span><span>${children || T('Loading\u2026')}</span></div>`;
}

export function Toggle({on, onChange, label, disabled}) {
  return html`<button type="button" role="switch" aria-checked=${!!on} aria-label=${label || ''}
    className=${'sg-switch' + (on ? ' is-on' : '')} disabled=${!!disabled}
    onClick=${() => !disabled && onChange(!on)}><span className="sg-knob" aria-hidden="true"></span></button>`;
}

export function Row({
  id, label, sub, value, desc, tag, children, onClick, onActivate, disabled, leading, trailing, className = '',
  hoverDetail = true,
}) {
  const s = useStore();
  const key = id || String(label);
  const active = s.rowActive === key;
  useEffect(() => {
    if (!s.rowActive) s.setRowActive(key);
  }, [s.rowActive, key]);
  const activate = () => {
    s.setRowActive(key);
    const d = onActivate ? onActivate() : null;
    if (d) s.showDetail(d);
    else if (hoverDetail && (desc || tag)) s.showDetail({title: label, text: desc || '', tag});
  };
  return html`<div className=${'sg-row' + (active ? ' is-active' : '') + (disabled ? ' is-disabled' : '') + (className ? ' ' + className : '')}
      data-row=${key} data-label=${label} data-desc=${desc || ''}
      onMouseEnter=${activate} onFocus=${activate} onClick=${onClick || activate}>
    ${leading ? html`<span className="sg-row-leading">${leading}</span>` : null}
    <span className="sg-row-main">
      <span className="sg-row-label">${T(label)}</span>
      ${sub ? html`<span className="sg-row-sub">${sub}</span>` : null}
    </span>
    <span className="sg-row-value">
      ${children != null ? children : value != null ? html`<span className="sg-row-text">${value}</span>` : null}
      ${tag ? html`<${RiskTag} risk=${tag}/>` : null}
      ${trailing || null}
    </span>
  </div>`;
}

export function Group({title, children, action, desc}) {
  return html`<section className="sg-group">
    ${title ? html`<div className="sg-group-head"><h3>${HEAD(title)}</h3>${action || null}</div>` : null}
    <div className="sg-rows">${children}</div>
  </section>`;
}

export function NumberField({
  value, onChange, min, max, step = 1, disabled, suffix, prefix, width = 84, integer = true, placeholder,
}) {
  const shown = value == null || value === '' ? '' : String(value);
  const [text, setText] = useState(shown);
  const focused = useRef(false);
  useEffect(() => {
    if (!focused.current) setText(shown);
  }, [shown]);
  const put = raw => {
    setText(raw);
    if (raw.trim() === '') return;
    const n = Number(raw);
    if (!Number.isFinite(n)) return;
    if (integer && !Number.isInteger(n)) return;
    if (min != null && n < min) return;
    if (max != null && n > max) return;
    onChange(n);
  };
  return html`<span className="sg-field" style=${{'--w': width + 'px'}}>
    ${prefix ? html`<span className="sg-prefix">${prefix}</span>` : null}
    <input className="sg-num" type="number" inputMode=${integer ? 'numeric' : 'decimal'} value=${text}
      min=${min ?? ''} max=${max ?? ''} step=${step} disabled=${!!disabled} placeholder=${placeholder || ''}
      onFocus=${() => { focused.current = true; }}
      onBlur=${() => { focused.current = false; setText(shown); }}
      onInput=${e => put(e.currentTarget.value)} />
    ${suffix ? html`<span className="sg-suffix">${suffix}</span>` : null}
  </span>`;
}

export function TextField({value, onChange, placeholder, disabled, width = 200, onEnter, type = 'text'}) {
  return html`<input className="sg-text" type=${type} value=${value ?? ''} disabled=${!!disabled}
    placeholder=${placeholder || ''} style=${{'--w': width + 'px'}}
    onInput=${e => onChange?.(e.currentTarget.value)}
    onKeyDown=${e => { if (e.key === 'Enter' && onEnter) onEnter(); }} />`;
}

export function Slider({value, min = 0, max = 100, step = 1, onChange, disabled, width = 150}) {
  const pct = max === min ? 0 : Math.max(0, Math.min(100, ((Number(value) - min) / (max - min)) * 100));
  return html`<input className="sg-slider" type="range" min=${min} max=${max} step=${step}
    value=${Number(value) || 0} disabled=${!!disabled} style=${{'--p': pct + '%', '--w': width + 'px'}}
    onInput=${e => onChange?.(Number(e.currentTarget.value))} />`;
}

export function Select({value, onChange, children, disabled, width}) {
  return html`<span className="sg-select-wrap" style=${width ? {'--w': width + 'px'} : null}>
    <select className="sg-select" value=${value ?? ''} disabled=${!!disabled}
      onChange=${e => onChange?.(e.currentTarget.value)}>${children}</select>
    <${Icon} name="chevron-down" />
  </span>`;
}

export function Stepper({value, onChange, min = 0, max = 99, disabled}) {
  const put = n => onChange?.(Math.max(min, Math.min(max, n)));
  return html`<span className="sg-stepper">
    <button type="button" disabled=${!!disabled || value <= min} aria-label=${T('Lower')} onClick=${() => put(Number(value) - 1)}>\u2212</button>
    <span className="sg-stepper-num">${value}</span>
    <button type="button" disabled=${!!disabled || value >= max} aria-label=${T('Raise')} onClick=${() => put(Number(value) + 1)}>+</button>
  </span>`;
}

export function SavePicker() {
  const s = useStore();
  const slots = s.state?.slots || [];
  if (slots.length < 2) return null;
  const info = s.slotInfo;
  return html`<${Group} title=${T('SAVE')}>
    <${Row} label=${T('Save to edit')} desc=${T('Pick which downloaded save to edit. Edits are kept per save.')} className="sg-utility"
      value=${info ? [info.file && /sce_sdmemory/i.test(info.file) ? T('Autosave') : T('Manual save'),
        info.subtitle, info.modified ? T('edited') : ''].filter(Boolean).join(' \u00b7 ') : ''}>
      <${Select} value=${s.slot || ''} onChange=${v => s.setSlot(v)} width=${260}>
        ${slots.map(x => html`<option value=${x.file}>${(/sce_sdmemory/i.test(x.file) ? T('Autosave') : T('Manual save') + ' ' + (/(\d{4})$/.exec(x.file)?.[1] || ''))} \u2014 ${x.subtitle || ''}${x.modified ? ' \u00b7 ' + T('edited') : ''}</option>`)}
      <//>
    <//>
  <//>`;
}

export function Section({title, blurb, children, actions, wide}) {
  const s = useStore();
  const ref = useRef(null);
  useEffect(() => {
    const first = ref.current?.querySelector('.sg-row[data-row]:not(.sg-utility)');
    if (first) {
      s.setRowActive(first.dataset.row);
      s.showDetail(first.dataset.desc
        ? {title: first.dataset.label, text: first.dataset.desc}
        : {title, text: blurb});
    } else {
      s.showDetail({title, text: blurb});
    }
  }, [title, blurb, s.tab]);
  return html`<div ref=${ref} className=${'sg-section' + (wide ? ' is-wide' : '')}>
    <div className="sg-section-head">
      <h2>${HEAD(title)}</h2>
      ${actions ? html`<div className="sg-actions">${actions}</div>` : null}
    </div>
    ${blurb ? html`<p className="sg-blurb">${T(blurb)}</p>` : null}
    ${s.state?.hasSession && EDIT_TABS.includes(s.tab) ? html`<${SavePicker}/>` : null}
    ${children}
  </div>`;
}

export function StatusPill({tone = '', children, onClick, title}) {
  return html`<button type="button" className=${'sg-status ' + tone} onClick=${onClick} title=${title || ''}>
    <span className="sg-dot" aria-hidden="true"></span><span className="sg-status-text">${children}</span>
  </button>`;
}

function Steps() {
  const s = useStore();
  const current = s.tab === 'send' ? 3 : s.tab === 'download' ? 1 : s.tab === 'connect' ? 0 : 2;
  return html`<nav className="sg-steps" aria-label=${T('Steps')}>
    ${STEPS.map(([tab, label], i) => html`<${Fragment} key=${tab}>
      ${i ? html`<span className="sg-step-sep" aria-hidden="true">\u203a</span>` : null}
      <button type="button" className=${'sg-step' + (current === i ? ' is-current' : '') + (current > i ? ' is-done' : '')}
        onClick=${() => s.go(tab)} disabled=${i > 2 && !s.state?.hasSession}>${HEAD(label)}</button>
    <//>`)}
  </nav>`;
}

export function TabBar() {
  const s = useStore();
  const has = !!s.state?.hasSession;
  // the tabs of the Edit step fold into one while the page is on another step (Upload / Save, Help), so the page's own
  // step keeps the room; choosing Edit opens them again
  const editing = EDIT_TABS.includes(s.tab);
  const tabs = has
    ? (editing ? [...EDIT_TABS, 'send', 'help'] : ['edit', 'send', 'help'])
    : ['connect', 'download', 'help'];
  const metaOf = id => id === 'edit' ? {label: 'EDIT', icon: 'sliders'} : SECTION_META[id];
  const go = id => s.go(id === 'edit' ? 'overview' : id);
  return html`<nav className="sg-tabs" aria-label=${T('Settings')}>
    ${tabs.map(id => {
      const m = metaOf(id);
      return html`<button key=${id} type="button" className=${'sg-tab' + (s.tab === id ? ' is-current' : '') + (id === 'edit' ? ' is-folded' : '')}
        aria-current=${s.tab === id ? 'page' : 'false'} onClick=${() => go(id)}>
        <${Icon} name=${m.icon}/><span>${HEAD(m.label)}</span>
      </button>`;
    })}
  </nav>`;
}

function Language() {
  const s = useStore();
  const langs = window.SGI18N?.LANGS || [['en', 'English']];
  return html`<label className="sg-lang">
    <${Icon} name="language"/>
    <select value=${s.lang} aria-label=${T('Language')} onChange=${e => s.setLang(e.currentTarget.value)}>
      ${langs.map(([code, name]) => html`<option value=${code} lang=${code}>${name}</option>`)}
    </select>
  </label>`;
}

function Header() {
  const s = useStore();
  const st = s.state;
  const status = s.offline ? ['bad', T('Engine offline')] : st?.console?.host
    ? [st.consoleStatus === 'ready' ? 'good' : 'warn', st.consoleStatus === 'ready' ? (st.console.name || st.console.host) : T('Console offline')]
    : ['', T('No console')];
  return html`<header className="sg-head">
    <div className="sg-title-row">
      <div className="sg-title">
        <span className="sg-eyebrow">${T('UNLOCKED GARAGE')}</span>
        <h1>${HEAD('Settings')}</h1>
      </div>
      <div className="sg-head-side">
        <${StatusPill} tone=${status[0]} onClick=${() => s.go('connect')} title=${T('The PS5 connection')}>${status[1]}<//>
        ${st?.version ? html`<span className="sg-version">v${st.version}</span>` : null}
        <${Language}/>
      </div>
    </div>
    <div className="sg-nav-row">
      <${TabBar}/>
    </div>
  </header>`;
}

function Detail() {
  const s = useStore();
  const d = s.detail || {};
  const [quality, setQuality] = useState(() => window.SGQuality3D?.current?.() || 'web');
  const [worn, setWorn] = useState(false);
  const chooseQuality = q => { try { window.SGQuality3D?.choose?.(q); } catch { /* a page without the setting */ } setQuality(q); };
  const wornLabel = d.model?.who === 'jason' ? T('On Jason') : T('On Lucia');
  return html`<aside className="sg-detail" aria-live="polite">
    <div className="sg-detail-inner">
      ${d.model ? html`<${Detail3D} model=${d.model} quality=${quality} worn=${worn} />`
        : d.car ? html`<${DetailCar3D} model=${d.car} quality=${quality} />` : null}
      ${d.tag ? html`<${RiskTag} risk=${d.tag}/>` : null}
      <h2>${HEAD(d.title || '')}</h2>
      ${d.model || d.car ? html`<div className="sg3d-quality-row">
        <${QualitySelect} quality=${quality} onChange=${chooseQuality} />
        ${d.model ? html`<span className="sg3d-wear"><${Toggle} on=${worn} onChange=${setWorn} label=${wornLabel}/><span>${wornLabel}</span></span>` : null}
      </div>` : null}
      ${d.text ? html`<p>${T(d.text)}</p>` : null}
    </div>
  </aside>`;
}

function Hints() {
  const s = useStore();
  const editing = !!s.slot && !['connect', 'download', 'send', 'help'].includes(s.tab);
  return html`<div className="sg-hints">
    ${editing ? html`<button type="button" className="sg-hint" onClick=${() => s.setters.reset()} disabled=${!s.count}>
      <span className="sg-glyph">\u25b3</span>${HEAD('Reset all')}</button>` : null}
    ${editing ? html`<button type="button" className="sg-hint" onClick=${s.saveEdits} disabled=${!s.count || s.busy}>
      <span className="sg-glyph">\u25a1</span>${HEAD('Save edits')}${s.count ? html`<span className="sg-count">${nf.format(s.count)}</span>` : null}</button>` : null}
    <button type="button" className="sg-hint" onClick=${s.back}><span className="sg-glyph">\u25cb</span>${HEAD('Back')}</button>
  </div>`;
}

function Foot() {
  const s = useStore();
  return html`<footer className="sg-foot">
    <div className="sg-foot-left">
      <${Steps}/>
      <span>${s.state?.slots?.length ? html`<b>${s.state.slots.length}</b> ${T('saves open')}` : T('Runs on your own computer. Nothing leaves it except the PS5 transfer.')}</span>
      ${s.state?.canQuit ? html`<button type="button" className="sg-link" onClick=${s.quit}>${T('Quit Unlocked Garage')}</button>` : null}
    </div>
    <${Hints}/>
  </footer>`;
}

function Toast() {
  const s = useStore();
  if (!s.toast) return null;
  return html`<div className=${'sg-toast ' + (s.toast.tone || '')} role="status">${s.toast.text}</div>`;
}

export function Shell({children, wide}) {
  return html`<${Fragment}>
    <div className="sg-bg" aria-hidden="true"></div>
    <div className="sg-app">
      <${Header}/>
      <main className=${'sg-main' + (wide ? ' is-wide' : '')}>
        <div className="sg-left" tabIndex="-1">${children}</div>
        ${wide ? null : html`<${Detail}/>`}
      </main>
      <${Foot}/>
      <${Toast}/>
    </div>
  <//>`;
}
