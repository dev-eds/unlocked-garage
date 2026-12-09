// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
import { Fragment, useEffect, useRef, useState } from './../html.js';
import { html } from './../html.js';
import { useStore } from './../store.js';
import { Button, Empty, Group, Loading, Row, Section, TextField } from './../components.js';
import { T, when } from './../lib.js';
import {
  discover, forgetConsole, inspectFile, openHistory, openLocalSave, openPlatformSave, useConsole,
} from './../api.js';
import { KeyFileGroup } from './../keyfile.js';

export function OpenSave({label = 'Open a save on this computer', desc}) {
  const s = useStore();
  const fileRef = useRef(null);
  const [info, setInfo] = useState(null);
  const [err, setErr] = useState('');
  const [busy, setBusy] = useState(false);

  async function pick(file) {
    if (!file) return;
    setBusy(true);
    setErr('');
    setInfo(null);
    try {
      let found = null;
      try {
        found = await inspectFile(file.name, file);
      } catch {
        found = null;
      }
      if (found && found.saves?.length === 1) {
        await openPlatformSave(found.id, found.saves[0].id, found.platform);
        await s.refresh();
        s.go('overview');
        s.say('The save is open.', 'good');
        return;
      }
      if (found && found.saves?.length > 1) {
        setInfo(found);
        return;
      }
      await openLocalSave(file.name, file);
      await s.refresh();
      s.go('overview');
      s.say('The save is open.', 'good');
    } catch (e) {
      setErr(e.message || 'That file could not be opened.');
    } finally {
      setBusy(false);
    }
  }

  async function openOne(save, platform) {
    if (!info) return;
    setBusy(true);
    setErr('');
    try {
      await openPlatformSave(info.id, save.id, platform || info.platform);
      await s.refresh();
      s.go('overview');
      s.say('The save is open.', 'good');
    } catch (e) {
      setErr(e.message || 'That save could not be opened.');
    } finally {
      setBusy(false);
    }
  }

  return html`<${Fragment}>
    <${Row} label=${label} desc=${desc || T('A decrypted PS5 save, an Xbox save download, a VIctory or Whiplash save, or a zip of one. Everything is read on this computer.')}
      value=${busy ? T('Opening\u2026') : T('Choose a file')}>
      <${Button} variant="primary" onClick=${() => fileRef.current?.click()} disabled=${busy}>${T('Choose a file')}<//>
      <input ref=${fileRef} type="file" hidden accept=".dat,.sav,.zip,.bin,.asav,.jsav,application/zip,application/octet-stream"
        onChange=${e => { const f = e.currentTarget.files?.[0]; e.currentTarget.value = ''; pick(f); }} />
    <//>
    ${err ? html`<${Row} label=${T('That file was not opened')} desc=${err} value=${T('Try another file')} />` : null}
    ${info ? html`<${Group} title=${T('WHICH SAVE')}>
      ${info.saves.map(sv => html`<${Row} key=${sv.id} label=${sv.title || sv.name || sv.slot}
        sub=${[sv.slot, sv.autosave ? T('Autosave') : '', sv.percent != null ? sv.percent.toFixed(1) + '%' : '', when(sv.time)].filter(Boolean).join(' \u00b7 ')}
        desc=${T('Open this save from the file you picked.')} value=${T('Open')}>
        <${Button} variant="small" onClick=${() => openOne(sv)}>${T('Open')}<//>
      <//>`)}
      ${info.platforms?.length > 1 ? html`<${Row} label=${T('Where this file comes from')} desc=${T('The file alone cannot tell an Xbox, VIctory or Whiplash save apart.')}
        value=${info.platform}>${info.platforms.map(p => html`<${Button} key=${p} variant="small" onClick=${() => openOne(info.saves[0], p)}>${p}<//>`)}<//>` : null}
    <//>` : null}
  <//>`;
}



export function ConnectScreen() {
  const s = useStore();
  const [found, setFound] = useState(null);
  const [searching, setSearching] = useState(false);
  const [host, setHost] = useState('');
  const [err, setErr] = useState('');
  const [history, setHistory] = useState(null);
  const [busy, setBusy] = useState(false);

  async function find() {
    setSearching(true);
    setErr('');
    try {
      const r = await discover();
      setFound(r.consoles || []);
    } catch (e) {
      setErr(e.message || 'No consoles answered.');
    } finally {
      setSearching(false);
    }
  }

  async function connectTo(addr) {
    setBusy(true);
    setErr('');
    try {
      const next = await useConsole(addr);
      await s.refresh();
      s.say('Connected to ' + (next?.console?.name || addr) + '.', 'good');
    } catch (e) {
      setErr(e.message || 'That address did not answer.');
    } finally {
      setBusy(false);
    }
  }

  async function forget() {
    setBusy(true);
    try {
      await forgetConsole();
      await s.refresh();
      s.say('The console was forgotten.');
    } catch (e) {
      setErr(e.message || 'The console could not be forgotten.');
    } finally {
      setBusy(false);
    }
  }

  useEffect(() => {
    let live = true;
    Promise.all([
      fetch('/api/local-history', {cache: 'no-store'}).then(r => r.json()).catch(() => ({sessions: []})),
      fetch('/api/offline-backups', {cache: 'no-store'}).then(r => r.json()).catch(() => ({backups: []})),
    ]).then(([a, b]) => { if (live) setHistory({sessions: a.sessions || [], backups: b.backups || []}); });
    return () => { live = false; };
  }, [s.state?.selectionId]);

  async function openEarlier(session) {
    setBusy(true);
    try {
      await openHistory(session);
      await s.refresh();
      s.go('overview');
      s.say('The earlier download is open.', 'good');
    } catch (e) {
      setErr(e.message || 'That download could not be opened.');
    } finally {
      setBusy(false);
    }
  }

  useEffect(() => {
    if (!host && s.state?.console?.host) setHost(s.state.console.host + ':8082');
  }, [s.state?.console?.host, host]);

  const c = s.state?.console;
  const ready = s.state?.consoleStatus === 'ready';
  return html`<${Section} title="CONNECT TO YOUR PS5" blurb="Run Garlic SaveMgr on the PS5 and keep it on the same home network as this computer. Unlocked Garage talks to it directly: there is no sign-in and no pairing.">
    <${Group} title=${T('PS5 CONNECTION')}>
      <${Row} label=${T('Console')} desc=${T('Garlic SaveMgr answers at this address. Unlocked Garage keeps the address; nothing else about the console is stored.')}
        value=${c ? (ready ? (c.name || c.host) : T('Not answering')) : T('Not connected')} tag=${c && ready ? 'tested' : null} />
      <${Row} label=${T('Find consoles on this network')} desc=${T('Sweeps the networks this computer is on for a Garlic SaveMgr. It takes a few seconds.')}
        value=${searching ? T('Looking\u2026') : ''}>
        <${Button} variant="primary" onClick=${find} disabled=${searching || busy}>${T('Find consoles')}<//>
      <//>
      <${Row} label=${T('Address')} desc=${T('The console\u2019s address and port, for example 192.168.1.20:8082. Port 8082 is assumed when none is given.')}>
        <${TextField} value=${host} onChange=${setHost} placeholder="192.168.1.20:8082" width=${190}
          onEnter=${() => host.trim() && connectTo(host.trim())}/>
        <${Button} variant="small" onClick=${() => host.trim() && connectTo(host.trim())} disabled=${busy || !host.trim()}>${T('Connect')}<//>
      <//>
      ${c ? html`<${Row} label=${T('Forget this console')} desc=${T('Unlocked Garage stops using this address. The console itself is untouched.')} value=${''}>
        <${Button} variant="small" onClick=${forget} disabled=${busy}>${T('Forget')}<//>
      <//>` : null}
      ${c?.host ? html`<${Row} label=${T('Load Garlic SaveMgr')} desc=${T('If Garlic SaveMgr is not running on the PS5, load it with PLDMGR: the same address, on port 8084.')} value=${T('Open')}>
        <${Button} variant="small" onClick=${() => window.open(`http://${c.host}:8084/#/payload/garlic-savemgr?src=default`, '_blank', 'noopener')}>${T('PLDMGR')}<//>
      <//>` : null}
    <//>
    <${KeyFileGroup}/>
    ${found ? html`<${Group} title=${T('FOUND')}>
      ${found.length ? found.map(x => html`<${Row} key=${x.url} label=${x.name || x.host} sub=${x.host} desc=${T('Use this Garlic SaveMgr.')} value=${T('Use')}>
        <${Button} variant="small primary" onClick=${() => connectTo(x.url || x.host)}>${T('Use')}<//>
      <//>`) : html`<${Row} label=${T('No console answered')} desc=${T('Check that Garlic SaveMgr is running on the PS5 and that both devices are on the same network.')} value=${''} />`}
    <//>` : null}
    ${err ? html`<p className="sg-error">${err}</p>` : null}

    <${Group} title=${T('LOAD A SAVE FROM THIS COMPUTER')}>
      <${OpenSave} desc=${T('Open a save file without a PS5 connection. PS5, Xbox, VIctory and Whiplash saves and zips are all read.')} />
    <//>

    ${history && (history.sessions.length || history.backups.length) ? html`<${Group} title=${T('EARLIER DOWNLOADS')}>
      ${history.sessions.map(id => html`<${Row} key=${id} label=${id} desc=${T('Open this earlier download of the PS5 again. Its edits and backup are still on this computer.')} value=${T('Open')}>
        <${Button} variant="small" onClick=${() => openEarlier(id)} disabled=${busy}>${T('Open')}<//>
      <//>`)}
      ${history.backups.map(id => html`<${Row} key=${id} label=${id} desc=${T('A backup saved on this computer. Open it without a PS5.')} value=${T('Backup')} />`)}
    <//>` : null}

    <${Group} title=${T('WHAT HAPPENS NEXT')}>
      <${Row} label=${T('1. Download the saves')} desc=${T('Unlocked Garage reads the story saves of the account you pick and keeps a backup of the originals here.')} value=${T('Download')} onClick=${() => s.go('download')} />
      <${Row} label=${T('2. Edit them')} desc=${T('Change money, ammo, clothes, cars, stats and the 100% checklist. Nothing is written to the PS5 until you send.')} value=${T('Edit')} onClick=${() => s.go('overview')} />
      <${Row} label=${T('3. Save back')} desc=${T('Save your edits, then send them back through Garlic SaveMgr with GTA VI closed on the console.')} value=${T('Save back')} onClick=${() => s.go('send')} />
    <//>
  <//>`;
}
