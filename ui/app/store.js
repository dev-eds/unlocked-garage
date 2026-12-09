// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// One store for the open download, the save picked, the edits waiting to be saved, and the API cache.
import { createContext, createElement, useCallback, useContext, useEffect, useMemo, useRef, useState } from './html.js';
import { api, cancelJob, getState, restoreOriginals, startDownload as apiDownload, startUpload as apiUpload } from './api.js';
import { SECTION_DEFAULTS } from './meta.js';
import { sleep } from './lib.js';

const Store = createContext(null);

const PAGE_VERSION = (() => {
  try {
    const el = document.querySelector('script[src*="app/main.js"]');
    return new URL(el.src).searchParams.get('v');
  } catch { return null; }
})();

const blankDraft = () => ({
  money: {}, ammo: {}, stats: {}, world: {}, raw: {}, completion: {}, guns: {},
  items: [], consumables: {}, missingAmmo: {}, garage: null,
});

const copy = o => JSON.parse(JSON.stringify(o || {}));
const pruneList = o => Object.fromEntries(Object.entries(o || {}).filter(([, v]) => v && v.length));

function countDraft(d) {
  if (!d) return 0;
  const len = o => Object.keys(o || {}).length;
  const arr = o => Object.values(o || {}).reduce((n, v) => n + (Array.isArray(v) ? v.length : 0), 0);
  return len(d.money) + len(d.ammo) + len(d.stats) + len(d.world) + len(d.raw) + len(d.completion)
    + arr(d.guns) + (d.items || []).length + arr(d.consumables) + arr(d.missingAmmo)
    + (d.garage ? (d.garage.add || []).length + (d.garage.untrack || []).length + Object.keys(d.garage.plates || {}).length : 0);
}

function patchBody(slot, d) {
  const body = {slot};
  if (Object.keys(d.money).length) body.money = Object.values(d.money);
  if (Object.keys(d.ammo).length) body.ammo = Object.values(d.ammo);
  if (Object.keys(d.stats).length) body.stats = Object.values(d.stats);
  if (Object.keys(d.world).length) body.world = copy(d.world);
  if (Object.keys(d.raw).length) body.raw = Object.values(d.raw);
  if (Object.keys(d.completion).length) body.completion = copy(d.completion);
  const guns = pruneList(d.guns);
  if (Object.keys(guns).length) body.guns = guns;
  if (d.items?.length) body.items = {add: d.items.map(x => ({owner: x.owner, item: x.item, ...(x.gun ? {gun: x.gun} : {})}))};
  const cons = pruneList(d.consumables);
  if (Object.keys(cons).length) body.consumables = cons;
  const miss = pruneList(d.missingAmmo);
  if (Object.keys(miss).length) body.missingAmmo = miss;
  if (d.garage) {
    const g = {};
    if (d.garage.add?.length) g.add = d.garage.add;
    if (d.garage.untrack?.length) g.untrack = d.garage.untrack;
    const plates = Object.values(d.garage.plates || {});
    if (plates.length) g.plates = plates;
    if (Object.keys(g).length) body.garage = g;
  }
  return body;
}

export function AppProvider({children}) {
  const [state, setState] = useState(null);
  const [offline, setOffline] = useState(false);
  const stateRef = useRef(null);
  const [tab, setTabState] = useState('connect');
  const tabRef = useRef('connect');
  const historyRef = useRef([]);
  const [slot, setSlot] = useState(null);
  const [detail, setDetail] = useState(SECTION_DEFAULTS.connect);
  const [cache, setCache] = useState({});
  const pending = useRef({});
  const [drafts, setDrafts] = useState({});
  const [busy, setBusy] = useState(false);
  const [toastMsg, setToastMsg] = useState(null);
  const toastTimer = useRef(null);
  const [exp, setExp] = useState(false);
  const [lang, setLangState] = useState(document.documentElement.lang || 'en');
  const [closed, setClosed] = useState(false);
  const [rowActive, setRowActive] = useState(null);
  const autoOpened = useRef(false);
  const lastJob = useRef({id: 0, status: ''});

  const toast = useCallback((text, tone = 'info') => {
    setToastMsg({text, tone, id: Date.now()});
    clearTimeout(toastTimer.current);
    toastTimer.current = setTimeout(() => setToastMsg(null), 6000);
  }, []);

  const poll = useCallback(async () => {
    try {
      const s = await getState();
      stateRef.current = s;
      setState(s);
      setOffline(false);
      if (PAGE_VERSION && s.version && s.version !== PAGE_VERSION && !window.SG_DEMO) {
        location.reload();
        return;
      }
      const job = s.job || {};
      if (job.id !== lastJob.current.id || job.status !== lastJob.current.status) {
        lastJob.current = {id: job.id, status: job.status};
        if (job.status === 'error' && job.error) {
          if (job.error.code === 'xbox_keys_missing') {
            toast('The key file is not set up yet. Add it on the Connect tab.', 'bad');
          } else {
            toast((job.error.detail || job.error.code || 'The task failed.') + '', 'bad');
          }
        }
      }
    } catch {
      setOffline(true);
    }
  }, [toast]);

  useEffect(() => {
    poll();
    const id = setInterval(poll, 1200);
    return () => clearInterval(id);
  }, [poll]);

  // keep the picked save valid
  useEffect(() => {
    const slots = state?.slots || [];
    if (!slots.length) {
      if (slot) setSlot(null);
      return;
    }
    if (!slot || !slots.some(x => x.file === slot)) setSlot(slots[0].file);
  }, [state?.slots, slot]);

  // first time a download is open, move from Connect/Download to the editor
  useEffect(() => {
    if (!state?.hasSession || autoOpened.current) return;
    autoOpened.current = true;
    if (tabRef.current === 'connect' || tabRef.current === 'download') {
      setTabState('overview');
      tabRef.current = 'overview';
      setDetail(SECTION_DEFAULTS.overview);
    }
  }, [state?.hasSession]);

  // no download open: an editor tab has nothing to edit
  useEffect(() => {
    if (!state || state.hasSession) return;
    if (['overview', ...Object.keys(SECTION_DEFAULTS).filter(k => !['connect', 'download', 'send', 'help'].includes(k))].includes(tabRef.current)) {
      setTabState('connect');
      tabRef.current = 'connect';
      setDetail(SECTION_DEFAULTS.connect);
    }
  }, [state?.hasSession]);

  // a different download means every cached read is stale
  const selection = state?.selectionId || '';
  const selectionRef = useRef(selection);
  useEffect(() => {
    if (selectionRef.current === selection) return;
    selectionRef.current = selection;
    setCache({});
    pending.current = {};
  }, [selection]);

  const go = useCallback(next => {
    if (!next || next === tabRef.current) return;
    historyRef.current.push(tabRef.current);
    tabRef.current = next;
    setTabState(next);
    setDetail(SECTION_DEFAULTS[next] || {title: '', text: ''});
    setRowActive(null);
    window.scrollTo({top: 0});
  }, []);

  const back = useCallback(() => {
    const prev = historyRef.current.pop() || 'connect';
    tabRef.current = prev;
    setTabState(prev);
    setDetail(SECTION_DEFAULTS[prev] || {title: '', text: ''});
    setRowActive(null);
  }, []);

  const showDetail = useCallback(d => {
    if (d) setDetail(d);
  }, []);

  const load = useCallback(async (key, path) => {
    if (pending.current[key]) return;
    pending.current[key] = true;
    try {
      const data = await api(path);
      setCache(c => ({...c, [key]: {data}}));
    } catch (error) {
      setCache(c => ({...c, [key]: {error}}));
    } finally {
      pending.current[key] = false;
    }
  }, []);

  const reload = useCallback(kind => {
    setCache(c => Object.fromEntries(Object.entries(c).filter(([k]) => !k.startsWith(kind + ':'))));
  }, []);

  const draft = useMemo(() => drafts[slot] || blankDraft(), [drafts, slot]);
  const editDraft = useCallback(fn => {
    if (!slot) return;
    setDrafts(prev => {
      const cur = prev[slot] || blankDraft();
      return {...prev, [slot]: fn(cur)};
    });
  }, [slot]);

  const setters = useMemo(() => ({
    setMoney(item, newValue, opts = {}) {
      const key = item.inv + ':' + item.idx;
      editDraft(d => {
        const money = {...d.money};
        if (newValue == null || Number(newValue) === Number(item.value)) delete money[key];
        else money[key] = {inv: item.inv, idx: item.idx, value: item.value, newValue: Number(newValue), label: item.kind, ...opts};
        return {...d, money};
      });
    },
    setAmmo(a, newValue) {
      const key = a.inv + ':' + a.idx;
      editDraft(d => {
        const ammo = {...d.ammo};
        if (newValue == null || Number(newValue) === Number(a.value)) delete ammo[key];
        else ammo[key] = {inv: a.inv, idx: a.idx, value: a.value, newValue: Number(newValue), label: a.label};
        return {...d, ammo};
      });
    },
    setStat(feature, entry, newValue) {
      const key = entry.group + ':' + entry.row;
      const val = entry.type === 'bool' ? !!newValue : Number(newValue);
      editDraft(d => {
        const stats = {...d.stats};
        if (newValue == null || (entry.type === 'bool' ? val === !!entry.value : val === Number(entry.value))) delete stats[key];
        else stats[key] = {group: entry.group, row: entry.row, base: entry.base, qual: entry.qual,
          owner: entry.owner, value: entry.value, newValue: val,
          label: feature?.label || ''};
        return {...d, stats};
      });
    },
    updateWorld(fn) {
      editDraft(d => ({...d, world: fn(copy(d.world))}));
    },
    updateCompletion(fn) {
      editDraft(d => ({...d, completion: fn(copy(d.completion))}));
    },
    setGuns(who, ids) {
      editDraft(d => ({...d, guns: {...d.guns, [who]: [...new Set(ids)]}}));
    },
    setConsumables(who, ids) {
      editDraft(d => ({...d, consumables: {...d.consumables, [who]: [...new Set(ids)]}}));
    },
    setMissingAmmo(who, ids) {
      editDraft(d => ({...d, missingAmmo: {...d.missingAmmo, [who]: [...new Set(ids)]}}));
    },
    toggleItem(owner, item) {
      editDraft(d => {
        const has = d.items.some(x => x.owner === owner && x.item === item);
        return {...d, items: has ? d.items.filter(x => !(x.owner === owner && x.item === item))
          : [...d.items, {owner, item}]};
      });
    },
    addItems(list) {
      editDraft(d => {
        const keys = new Set(d.items.map(x => x.owner + ':' + x.item));
        const add = list.filter(x => !keys.has(x.owner + ':' + x.item));
        return {...d, items: [...d.items, ...add]};
      });
    },
    setRaw(section, path, value, newValue, label) {
      const key = section + ':' + JSON.stringify(path);
      editDraft(d => {
        const raw = {...d.raw};
        if (newValue === value) delete raw[key];
        else raw[key] = {section, path, value, newValue, label};
        return {...d, raw};
      });
    },
    updateGarage(fn) {
      editDraft(d => ({...d, garage: fn(d.garage || {add: [], untrack: [], plates: {}})}));
    },
    reset() {
      if (!slot) return;
      setDrafts(prev => ({...prev, [slot]: blankDraft()}));
      toast('Changes not saved have been cleared for this save.');
    },
  }), [editDraft, slot, toast]);

  const count = countDraft(draft);

  const saveEdits = useCallback(async () => {
    if (!slot || busy) return false;
    const d = drafts[slot] || blankDraft();
    if (!countDraft(d)) {
      toast('There are no changes to save.');
      return false;
    }
    setBusy(true);
    toast('Saving your edits to the downloaded saves\u2026');
    try {
      await api('/api/patch', patchBody(slot, d));
      let last = null;
      for (let i = 0; i < 300; i++) {
        await sleep(400);
        last = await getState();
        stateRef.current = last;
        setState(last);
        const job = last.job || {};
        if (job.status === 'error') {
          const refused = job.error || {};
          const err = new Error(refused.detail || refused.code || 'The edit was refused.');
          err.code = refused.code || null;
          throw err;
        }
        if (job.status !== 'running') break;
      }
      if (last?.job?.status === 'error') throw new Error(last.job.error?.detail || 'The edit was refused.');
      setDrafts(prev => ({...prev, [slot]: blankDraft()}));
      setCache({});
      pending.current = {};
      toast('Edits saved. Send them back from Save back.', 'good');
      return true;
    } catch (e) {
      if (e?.code === 'xbox_keys_missing') {
        toast('The key file is not set up yet. Add it on the Connect tab.', 'bad');
        go('connect');
      } else toast(e.message || 'The edit was refused.', 'bad');
      return false;
    } finally {
      setBusy(false);
    }
  }, [slot, busy, drafts, toast]);

  const download = useCallback(async () => {
    if (busy) return;
    setBusy(true);
    try {
      await apiDownload();
      go('download');
      toast('Downloading the saves from the PS5\u2026');
      setTimeout(poll, 600);
    } catch (e) {
      if (e?.code === 'xbox_keys_missing') {
        toast('The key file is not set up yet. Add it on the Connect tab.', 'bad');
        go('connect');
      } else toast(e.message || 'The download was refused.', 'bad');
    } finally {
      setBusy(false);
    }
  }, [busy, go, poll, toast]);

  const send = useCallback(async all => {
    if (busy) return;
    if (count > 0) {
      toast('Save your edits first, then send them back.', 'bad');
      go('send');
      return;
    }
    setBusy(true);
    try {
      await apiUpload(all);
      go('send');
      toast(all ? 'Sending every save back to the PS5\u2026' : 'Sending the edited saves back to the PS5\u2026');
      setTimeout(poll, 600);
    } catch (e) {
      toast(e.message || 'The send was refused.', 'bad');
    } finally {
      setBusy(false);
    }
  }, [busy, count, go, poll, toast]);

  const restore = useCallback(async () => {
    if (!slot || busy) return;
    if (!window.confirm('Put the original saves back and forget every saved edit?')) return;
    setBusy(true);
    try {
      await restoreOriginals(slot);
      setDrafts(prev => ({...prev, [slot]: blankDraft()}));
      setCache({});
      await poll();
      toast('The originals are back.', 'good');
    } catch (e) {
      toast(e.message || 'The originals could not be put back.', 'bad');
    } finally {
      setBusy(false);
    }
  }, [slot, busy, poll, toast]);

  const cancel = useCallback(async () => {
    try { await cancelJob(); } catch { /* already over */ }
    setTimeout(poll, 300);
  }, [poll]);

  const quit = useCallback(async () => {
    try {
      await api('/api/quit', {});
      setClosed(true);
    } catch (e) {
      toast(e.message || 'Unlocked Garage could not close.', 'bad');
    }
  }, [toast]);

  const setLang = useCallback(async code => {
    try {
      await window.SGI18N?.setLang(code, true);
      setLangState(code);
    } catch { /* keep English */ }
  }, []);

  const jobs = state?.job || {};
  const value = {
    state, offline, tab, slot, setSlot, detail, setDetail: showDetail, showDetail, go, back, history: historyRef.current,
    cache, load, reload, draft, count, setters, busy, saveEdits, download, send, restore, cancel, quit,
    exp, setExp, lang, setLang, toast: toastMsg, say: toast, rowActive, setRowActive, closed,
    slotInfo: (state?.slots || []).find(x => x.file === slot) || null, job: jobs,
    refresh: poll,
  };

  return createElement(Store.Provider, {value}, children);
}

export const useStore = () => useContext(Store);

/** A cached GET for the open save. `kind` names the cache bucket, `path` the API URL. */
export function useResource(kind, path) {
  const s = useStore();
  const key = s.slot ? `${kind}:${s.slot}:${s.state?.selectionId || ''}` : null;
  const entry = key ? s.cache[key] : null;
  useEffect(() => {
    if (key && !entry) s.load(key, path);
  }, [key, path, entry, s]);
  return {
    data: entry?.data || null,
    error: entry?.error || null,
    loading: !!key && !entry,
    reload: () => s.reload(kind),
  };
}
