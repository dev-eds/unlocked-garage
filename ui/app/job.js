// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
import { html } from './html.js';
import { useStore } from './store.js';
import { Button, Group, Row } from './components.js';
import { T, num, sentence } from './lib.js';

const STAGES = {
  preparing: 'Preparing the transfer',
  connecting: 'Connecting to the PS5',
  mount: 'Mounting the saves',
  mounted: 'Saves mounted',
  download: 'Reading the saves',
  decrypt: 'Unlocking the saves',
  files: 'Reading the save files',
  need_power: 'Waiting for Garlic SaveMgr on the PS5',
  choose_account: 'Which save folder?',
  encrypt: 'Packing the saves',
  upload: 'Writing the saves back',
  uploaded: 'The saves are back on the PS5',
  importing: 'Importing the saves',
  saving: 'Saving your edits',
  repacking: 'Re-packing for PS Plus cloud',
  ready_to_upload: 'Ready to send back',
  done: 'Done',
  error: 'Stopped',
};

export const stageText = job => STAGES[job?.stage] || (job?.stage ? sentence(String(job.stage).replace(/_/g, ' ')) : '');

export function JobPanel({compact}) {
  const s = useStore();
  const job = s.job || {};
  if (!job.kind && job.status === 'idle') return null;
  const running = job.status === 'running';
  const total = job.progress?.total;
  const done = job.progress?.files;
  const pct = total ? Math.min(100, Math.round((done / total) * 100)) : null;
  const err = job.error;
  const errText = e => e.code === 'xbox_keys_missing'
    ? T('The key file is not set up yet. Add it on the Connect tab.')
    : (e.detail || e.code || T('Error'));
  return html`<${Group} title=${T('PROGRESS')}>
    <${Row} label=${stageText(job) || T('Working')} sub=${job.hint || ''}
      tag=${job.status === 'error' ? 'danger' : running ? 'caution' : job.status === 'done' ? 'tested' : null}
      desc=${job.hint || T('The engine reports each step here. Keep the PS5 on and GTA VI closed while a send-back runs.')}
      value=${total ? `${num(done || 0)} / ${num(total)}` : running ? T('Working\u2026') : ''}>
      ${running ? html`<${Button} variant="small" onClick=${s.cancel}>${T('Cancel')}<//>` : null}
    <//>
    ${pct != null ? html`<div className="sg-progress" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow=${pct}><span style=${{width: pct + '%'}}></span></div>` : null}
    ${err ? html`<${Row} label=${T('What went wrong')} desc=${errText(err)} tag="danger" value=${err.code || T('Error')} />` : null}
    ${!compact && job.log?.length ? job.log.slice(-5).map((line, i) => html`<${Row} key=${i} label=${line.label || line.what || line.m || T('Step')} value=${line.to != null ? String(line.to) : ''} desc=${line.from != null ? T('Was') + ' ' + line.from : ''} />`) : null}
  <//>`;
}
