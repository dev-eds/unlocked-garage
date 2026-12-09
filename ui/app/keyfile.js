// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// The key file: the game encrypts its saves, and the editor unlocks them with the key values the player gives it.
import { useEffect, useRef, useState } from './html.js';
import { html } from './html.js';
import { useStore } from './store.js';
import { Button, Group, Row } from './components.js';
import { T } from './lib.js';
import { fetchKeys, keyStatus, uploadKeys } from './api.js';

export function KeyFileGroup() {
  const s = useStore();
  const fileRef = useRef(null);
  const [keys, setKeys] = useState(null);          // null while asking
  const [busy, setBusy] = useState(false);

  const load = () => keyStatus().then(x => setKeys(!!x.keys)).catch(() => setKeys(false));
  useEffect(() => { load(); }, []);

  async function run(task, done) {
    setBusy(true);
    try {
      await task();
      await load();
      s.say(done, 'good');
    } catch (e) {
      s.say(e?.message || 'That did not work. Try again.', 'bad');
    } finally {
      setBusy(false);
    }
  }

  const fetchIt = () => run(fetchKeys, 'Key file saved.');
  async function onFile(e) {
    const file = e.target.files?.[0];
    e.target.value = '';
    if (!file) return;
    const bytes = new Uint8Array(await file.arrayBuffer());
    await run(() => uploadKeys(bytes), 'Key file saved.');
  }

  return html`<${Group} title=${T('KEY FILE')}>
    <${Row} label=${T('Key file')} value=${keys === null ? T('Checking\u2026') : keys ? T('Ready') : T('Not set')}
      tag=${keys ? 'tested' : 'caution'}
      desc=${T('The game encrypts its saves. Unlocked Garage unlocks them with the key values from the key file (alfizari\u2019s GTA-6-Save-decrypt). Only the values are kept, on this computer.')} />
    <${Row} label=${T('Add the key file')} desc=${T('Download it from GitHub when you click, or load a copy you already have.')} value=${''}>
      <${Button} variant="small primary" disabled=${busy} onClick=${fetchIt}>${T('Download the key file')}<//>
      <${Button} variant="small" disabled=${busy} onClick=${() => fileRef.current?.click()}>${T('Load the file myself')}<//>
      <input ref=${fileRef} type="file" accept=".json,.py,.txt" style=${{display: 'none'}} onChange=${onFile} />
    <//>
  <//>`;
}
