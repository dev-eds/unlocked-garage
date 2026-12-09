// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
import { Fragment, useState } from './../html.js';
import { html } from './../html.js';
import { useStore, useResource } from './../store.js';
import { Button, Group, Loading, Row, Section } from './../components.js';
import { api } from './../api.js';
import { T, bytes, num } from './../lib.js';

export function FixScreen() {
  const s = useStore();
  const file = s.slot ? encodeURIComponent(s.slot) : '';
  const {data: W, loading} = useResource('world', '/api/world?file=' + file);
  const [cloud, setCloud] = useState(null);
  const [checking, setChecking] = useState(false);
  const [err, setErr] = useState('');
  const bank = (s.slotInfo?.items || []).find(x => x.kind === 'bank');
  const repair = W?.levels?.repair;
  const stuck = (W?.levels?.characters || []).filter(c => Object.values(c.levels || {}).some(l => l.stuck) || c.body?.needsRepair);

  async function checkCloud() {
    setChecking(true); setErr('');
    try { setCloud(await api('/api/cloud-check')); }
    catch (e) { setErr(e.message || 'The check failed.'); }
    finally { setChecking(false); }
  }
  const makeSpendable = () => {
    if (!bank) return;
    s.setters.setMoney(bank, bank.max, {label: 'Bank account (made spendable)'});
    s.say('The bank will be set to $' + num(bank.max) + ', all in its own boxes, when you save edits.', 'good');
  };
  const fixLevels = () => {
    if (!repair) return;
    s.setters.updateWorld(w => ({...w, levels: {...repair}}));
    s.say('The stuck levels and body copies will be repaired when you save edits.', 'good');
  };
  const reload = () => {
    s.reload('world'); s.reload('completion'); s.reload('slot'); s.reload('savedata');
    s.say('The save is being read again.', 'good');
  };
  return html`<${Section} title="FIX A PROBLEM" blurb="Repairs for the problems players report: a stuck shop, a broken wardrobe, a hideout that will not complete, money you cannot spend.">
    ${err ? html`<p className="sg-error">${err}</p>` : null}
    <${Group} title=${T('COMMON PROBLEMS')}>
      <${Row} label=${T('The bank money is not spendable')} desc=${T('An older editor left money in Family Savings boxes under the bank, which BuckMe shows but shops cannot spend. This sets the bank to what its own boxes hold and empties the stacks it no longer needs.')}
        value=${bank ? '$' + num(bank.value) + ' / $' + num(bank.max) : ''} tag=${bank && bank.foreignBoxes ? 'experimental' : null}>
        <${Button} variant="small" onClick=${makeSpendable} disabled=${!bank || bank.value === bank.max}>${T('Make spendable')}<//>
      <//>
      <${Row} label=${T('A strength, cardio or focus level is stuck')} desc=${T('Repairs the copies in the character record and the stats, and takes a level past the top back to it. Strength above 3 is stuck for Jason and above 4 for Lucia.')}
        value=${stuck.length ? stuck.map(c => c.name || c.key).join(', ') : T('Nothing stuck')} tag=${repair ? 'experimental' : null}>
        <${Button} variant="small" onClick=${fixLevels} disabled=${!repair}>${T('Repair levels')}<//>
      <//>
      <${Row} label=${T('The hair or tattoo shop is stuck')} desc=${T('Try the Wardrobe and gear section, or the story hairstyle repair. If another tool edited this save, a game-written save is safer.')} value=${''} onClick=${() => s.go('wardrobe')} />
      <${Row} label=${T('A hideout will not complete')} desc=${T('The Completion tab can mark the watch a hideout is waiting for as picked up, when the character already owns it. Experimental.')} value=${T('Completion')} onClick=${() => s.go('completion')} />
      <${Row} label=${T('Edits did not show in the game')} desc=${T('Load the exact save you edited from Load Game, not Continue, unless it was the Autosave. Turn off PS Plus auto-sync for GTA VI.')} value=${T('Help')} onClick=${() => s.go('help')} />
    <//>
    <${Group} title=${T('THE SAVE FILE')}>
      <${Row} label=${T('Read the save again')} desc=${T('Reads this save fresh from this computer. Unsaved changes are kept.')} value=${T('Reload')}>
        <${Button} variant="small" onClick=${reload}>${T('Reload')}<//>
      <//>
      <${Row} label=${T('Put the original saves back')} desc=${T('Returns the original containers to this download and forgets the edits saved for it. The other saves keep theirs.')} value=${s.slotInfo?.modified ? T('Edited') : T('Original')} tag=${s.slotInfo?.modified ? 'caution' : null}>
        <${Button} variant="small" onClick=${s.restore} disabled=${!s.slotInfo?.modified || s.busy}>${T('Restore')}<//>
      <//>
    <//>
    <${Group} title=${T('CHECK MY SAVES FOR CLOUD PROBLEMS')} action=${html`<${Button} variant="small" onClick=${checkCloud} disabled=${checking || !s.state?.hasSession}>${checking ? T('Checking\u2026') : T('Check')}<//>`}>
      <${Row} label=${T('PS Plus cloud')} desc=${T('Checks whether each save is stored uncompressed with room an older send-back left behind, which can make PS Plus refuse it with CE-100028-1.')}
        value=${cloud ? (cloud.flagged ? `${num(cloud.flagged)} ${T('flagged')}` : T('All clear')) : (checking ? T('Checking\u2026') : T('Not checked'))}
        tag=${cloud?.flagged ? (cloud.fixable ? 'experimental' : 'danger') : cloud ? 'tested' : null} />
      ${cloud?.slots?.map(x => html`<${Row} key=${x.file} label=${x.file} sub=${[x.kind, x.allocation, x.repacked ? T('re-packed') : ''].filter(Boolean).join(' \u00b7 ')}
        desc=${(x.problems || []).join(' ') || T('No cloud problem was found in this save.')}
        value=${bytes(x.imageBytes)} tag=${x.flagged ? 'caution' : 'tested'} />`)}
      ${loading ? html`<${Loading}/>` : null}
    <//>
    <${Group} title=${T('LAST RESORT')}>
      <${Row} label=${T('Quit Unlocked Garage')} desc=${T('Closes the editor and its local engine. A transfer that is running must finish or be cancelled first.')} value=${s.state?.canQuit ? '' : T('Browser')}>
        <${Button} variant="small" onClick=${s.quit} disabled=${!s.state?.canQuit || s.job?.status === 'running'}>${T('Quit')}<//>
      <//>
    <//>
  <//>`;
}
