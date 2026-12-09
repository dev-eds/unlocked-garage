// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
import { useState } from './../html.js';
import { html } from './../html.js';
import { useStore } from './../store.js';
import { Button, Empty, Group, Row, Section } from './../components.js';
import { JobPanel, stageText } from './../job.js';
import { OpenSave } from './connect.js';
import { chooseAccount } from './../api.js';
import { KeyFileGroup } from './../keyfile.js';
import { T, bytes, num, when } from './../lib.js';

export function DownloadScreen() {
  const s = useStore();
  const st = s.state;
  const job = s.job || {};
  const [choosing, setChoosing] = useState(false);
  const running = job.status === 'running';
  const choose = job.stage === 'choose_account' || (job.accounts && job.accounts.length);

  async function pick(acc) {
    setChoosing(true);
    try {
      await chooseAccount(acc.id, acc.title);
      s.say('Downloading the save folder you picked\u2026');
      setTimeout(s.refresh, 500);
    } catch (e) {
      s.say(e.message || 'That save folder could not be picked.', 'bad');
    } finally {
      setChoosing(false);
    }
  }

  return html`<${Section} title="DOWNLOAD YOUR SAVES" blurb="Unlocked Garage reads the GTA VI story saves of the account you pick, unlocks them here, and keeps a backup of the originals on this computer before anything changes.">
    <${Group} title=${T('FROM THE PS5')}>
      <${Row} label=${T('Download the saves')} desc=${T('Reads every GTA VI story save of the console\u2019s account: the Autosave and every manual slot. A backup of the originals is kept on this computer.')}
        value=${running && job.kind === 'download' ? (stageText(job) || T('Working\u2026')) : st?.consoleStatus === 'ready' ? T('Ready') : T('Connect a console first')}
        tag=${st?.consoleStatus === 'ready' ? 'tested' : 'caution'}>
        <${Button} variant="primary" onClick=${s.download} disabled=${running || s.busy || st?.consoleStatus !== 'ready'}>${T('Download')}<//>
      <//>
      ${st?.consoleStatus !== 'ready' ? html`<${Row} label=${T('No PS5 yet')} desc=${T('Connect to Garlic SaveMgr first, or open a save file on this computer without a console.')} value=${T('Connect')} onClick=${() => s.go('connect')} />` : null}
    <//>
    ${choose ? html`<${Group} title=${T('WHICH SAVE FOLDER')}>
      <${Row} label=${T('The PS5 has more than one GTA VI save folder')} desc=${T('Pick the account and game copy to download. Only that folder is edited and sent back.')} value=${''} />
      ${(job.accounts || []).map(a => html`<${Row} key=${a.id + ':' + (a.title || '')} label=${a.name || a.id}
        sub=${[a.title, a.region, a.savedAt ? when(a.savedAt) : ''].filter(Boolean).join(' \u00b7 ')}
        desc=${T('Only this save folder is downloaded, edited and sent back.')} value=${T('Choose')}>
        <${Button} variant="small primary" disabled=${choosing} onClick=${() => pick(a)}>${T('Choose')}<//>
      <//>`)}
    <//>` : null}
    <${KeyFileGroup}/>
    <${JobPanel}/>
    ${st?.hasSession && st.slots?.length ? html`<${Group} title=${T('SAVES IN THIS DOWNLOAD')}>
      ${st.slots.map(sl => html`<${Row} key=${sl.file} label=${/sce_sdmemory/i.test(sl.file) ? T('Autosave') : T('Manual save') + ' ' + (/(\d{4})$/.exec(sl.file)?.[1] || '')}
        sub=${[sl.subtitle, sl.savedAt ? when(sl.savedAt) : '', sl.modified ? T('edited') : ''].filter(Boolean).join(' \u00b7 ')}
        desc=${T('Pick this save to edit. Its edits are kept separately from the other saves in the download.')}
        value=${bytes(sl.size)}>
        <${Button} variant="small" onClick=${() => { s.setSlot(sl.file); s.go('overview'); }}>${T('Edit')}<//>
      <//>`)}
      <${Row} label=${T('Go to the editor')} desc=${T('Every save of the download is ready to edit.')} value=${T('Open')} onClick=${() => s.go('overview')} />
    <//>` : null}
    <${Group} title=${T('WITHOUT A PS5')}>
      <${OpenSave} desc=${T('Open a GTA VI save you already have on this computer: PS5, Xbox, VIctory or Whiplash.')} />
    <//>
  <//>`;
}
