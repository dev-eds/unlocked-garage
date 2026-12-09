// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
import { html, useState } from './../html.js';
import { useStore } from './../store.js';
import { Button, Empty, Group, Row, Section } from './../components.js';
import { JobPanel } from './../job.js';
import { T, num, when } from './../lib.js';
import { exportSave, exportDownloadUrl } from './../api.js';

export function SendScreen() {
  const s = useStore();
  const st = s.state;
  const slots = st?.slots || [];
  const modified = slots.filter(x => x.modified);
  const job = s.job || {};
  const running = job.status === 'running';
  const canSend = !!st?.readyToUpload && modified.length && !running;
  const [exporting, setExporting] = useState('');
  const [exportErr, setExportErr] = useState('');
  // A copy written for another platform comes back as a file the browser saves; the engine keeps the export and
  // answers a download address, so the page never handles the bytes.
  async function saveCopy(target) {
    if (exporting || s.busy || running) return;
    setExporting(target); setExportErr('');
    try {
      const body = st?.hasSession && s.slot
        ? {target, file: s.slot}
        : {target, selectionId: st?.selectionId};
      if (target === 'xbox') body.mode = 'blobs';
      const out = await exportSave(body);
      const a = document.createElement('a');
      a.href = exportDownloadUrl(out.id);
      a.download = out.name || '';
      document.body.appendChild(a); a.click(); a.remove();
      s.say(out.name ? `Saving ${out.name}\u2026` : 'Saving the copy\u2026', 'good');
    } catch (e) {
      setExportErr(e.message || 'The copy could not be written.');
    } finally {
      setExporting('');
    }
  }
  return html`<${Section} title="Upload / Save" blurb="Save your edits, then upload the edited saves back through Garlic SaveMgr. Keep GTA VI closed on the PS5 while the transfer runs.">
    ${!st?.hasSession ? html`<${Row} label=${T('No download is open')} desc=${T('Connect to the PS5 and download the saves first.')} value=${T('Connect')} onClick=${() => s.go('connect')} />` : null}

    <${Group} title=${T('YOUR EDITS')}>
      <${Row} label=${T('Changes not saved yet')} desc=${T('Edits are applied to the original save and the original is backed up before anything changes.')}
        value=${s.count ? num(s.count) : T('None')} tag=${s.count ? 'caution' : null}>
        ${s.count ? html`<span className="sg-was">${num(s.count)}</span>` : null}
        <${Button} variant="primary small" onClick=${s.saveEdits} disabled=${!s.count || s.busy || running}>${T('Save edits')}<//>
      <//>
      <${Row} label=${T('Ready to send')} desc=${T('Saved edits are packed and encrypted, then written back into the PS5\u2019s save images.')}
        value=${st?.readyToUpload ? T('Yes') : T('Not yet')} tag=${st?.readyToUpload ? 'tested' : null} />
    <//>

    <${Group} title=${T('SEND BACK')}>
      <${Row} label=${T('Send the edited saves back')} desc=${T('Writes only the saves you edited; the console keeps its own copy of the rest. Keep GTA VI closed on the PS5.')}
        value=${running ? T('Working\u2026') : canSend ? T('Ready') : s.count ? T('Save first') : T('Nothing edited')}>
        <${Button} variant="primary" onClick=${() => s.send(false)} disabled=${!canSend}>${T('Send back')}<//>
      <//>
      <${Row} label=${T('Send every save unchanged too')} desc=${T('Writes every save of the download back, including the ones you did not edit, exactly as the console sent them.')}
        value=${T('All saves')}>
        <${Button} variant="small" onClick=${() => s.send(true)} disabled=${!st?.hasSession || running || s.count > 0}>${T('Send all')}<//>
      <//>
      ${st?.consoleStatus !== 'ready' ? html`<${Row} label=${T('The PS5 is not answering')} desc=${T('Check Garlic SaveMgr on the console and the home network, then try again.')} value=${T('Offline')} tag="caution" />` : null}
    <//>

    <${Group} title=${T('SAVE A COPY ON THIS COMPUTER')}>
      <${Row} label=${T('Save an Xbox copy')} desc=${T('Writes this save as an Xbox-format zip: Save Game Data and Save Game Header. It goes back to an Xbox with the tool you use to copy saves; Unlocked Garage has no Xbox cloud connection.')}
        value=${exporting === 'xbox' ? T('Writing\u2026') : T('Zip')}>
        <${Button} variant="small primary" onClick=${() => saveCopy('xbox')} disabled=${!!exporting || s.busy || running || (!st?.hasSession && !st?.selectionId)}>${T('Save')}<//>
      <//>
      <${Row} label=${T('Save a PS5 file')} desc=${T('Writes the unlocked save file for this computer. Open it again under Load a save from this computer, or put it back into a PS5 download with the recovery option.')}
        value=${exporting === 'ps5-file' ? T('Writing\u2026') : T('File')}>
        <${Button} variant="small primary" onClick=${() => saveCopy('ps5-file')} disabled=${!!exporting || s.busy || running || (!st?.hasSession && !st?.selectionId)}>${T('Save')}<//>
      <//>
      <${Row} label=${T('Save a PS5 container')} desc=${T('Writes the encrypted file as the PS5 keeps it, for Garlic Manager on a jailbroken PS5. Needs the key file on the Connect tab.')}
        value=${exporting === 'ps5-container' ? T('Writing\u2026') : T('Container')} tag="experimental">
        <${Button} variant="small primary" onClick=${() => saveCopy('ps5-container')} disabled=${!!exporting || s.busy || running || (!st?.hasSession && !st?.selectionId)}>${T('Save')}<//>
      <//>
      ${exportErr ? html`<p className="sg-error">${exportErr}</p>` : null}
    <//>

    <${Group} title=${T('BEFORE YOU SEND')}>
      <${Row} label=${T('Close GTA VI on the PS5')} desc=${T('A game left open, or in rest mode, still has the old save and can write it over your edits.')} value=${T('Must')} />
      <${Row} label=${T('Keep Garlic SaveMgr running')} desc=${T('The console must answer on the home network while the send-back runs. Start it again from the Connect tab if it stopped.')} value=${T('Must')} />
      ${modified.some(x => /sce_sdmemory/i.test(x.file)) ? html`<${Row} label=${T('You edited the Autosave')} desc=${T('Start GTA VI with Continue and load nothing else first. Loading any other save makes the game autosave over your edits. Manual saves are safer.')} value=${T('Careful')} tag="danger" />` : null}
    <//>

    <${JobPanel}/>
    ${st?.hasSession ? html`<${Group} title=${T('SAVED EDITS IN THIS DOWNLOAD')}>
      ${modified.length ? modified.map(sl => html`<${Group} key=${sl.file} title=${/sce_sdmemory/i.test(sl.file) ? T('Autosave') : T('Manual save') + ' ' + (/(\d{4})$/.exec(sl.file)?.[1] || '')}>
        <${Row} label=${sl.subtitle || sl.file} sub=${[sl.editedAt ? when(sl.editedAt) : '', sl.changes?.length ? `${num(sl.changes.length)} changes` : ''].filter(Boolean).join(' \u00b7 ')}
          desc=${T('Put this save\u2019s original back and forget its edits. The other saves keep theirs.')} value=${T('Edited')} tag="caution">
          <${Button} variant="small" onClick=${s.restore} disabled=${running || s.busy}>${T('Put the original back')}<//>
        <//>
        ${(sl.changes || []).slice(0, 30).map((c, i) => html`<${Row} key=${i} label=${c.label || c.kind || T('Change')}
          value=${c.from != null && c.to != null ? `${c.from} \u2192 ${c.to}` : (c.to != null ? String(c.to) : '')} />`)}
      <//>`) : html`<${Row} label=${T('Nothing has been saved yet')} desc=${T('Make changes in the editor, then choose Save edits above.')} value=${T('None')} onClick=${() => s.go('overview')} />`}
    <//>` : null}
    ${st?.snapshot?.date ? html`<p className="sg-fine">${T('Download')} ${st.snapshot.date}${st.snapshot.sent ? ' \u00b7 ' + T('sent before') : ''}</p>` : null}
  <//>`;
}
