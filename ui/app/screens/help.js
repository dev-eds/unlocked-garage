// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
import { html } from './../html.js';
import { useStore } from './../store.js';
import { Group, Row, Section } from './../components.js';
import { T, when } from './../lib.js';

const TOPICS = [
  ['labels', 'What the labels mean',
    'Every edit carries a label. Tested on PS5 means a real console loaded the edited save and the game kept it. Not tested yet means it is built from game-written saves but nobody has confirmed it on a PS5. Experimental means it is new research: keep a copy of your save. Can break your save marks the raw editors where any value can be written.'],
  ['backup', 'Where the original save is kept',
    'Every download is kept on this computer with the very containers the PS5 sent. When you save edits, the original stays in that download folder and the edited save is written next to it, so Put the original back returns the save exactly as the console had it.'],
  ['autosave', 'Autosave and manual saves',
    'The game writes over the Autosave as soon as it saves again, so edits to it are easy to lose. For edits that stick, save to a manual slot in the game, download again and edit that save. After a send-back, start GTA VI with Continue and load nothing else first.'],
  ['garlic', 'Garlic SaveMgr',
    'Unlocked Garage talks to Garlic SaveMgr on the PS5 over the home network, on port 8082. Nothing is installed on the console by Unlocked Garage and the save itself needs no jailbreak. The console does the encryption and decryption.'],
  ['cloud', 'PS Plus cloud',
    'If PS Plus auto-sync is on for GTA VI, it can replace an edited save with the older copy in cloud storage. Turn auto-sync off for GTA VI before you send a save back.'],
  ['guide', 'Load a save from the PS5 and save a copy',
    'Start Garlic SaveMgr on the PS5 and keep it on the home network. On Connect, click Find consoles (or type its address) and set up the key file. On Download, click Download and then Edit. Change what you want, click Save edits on Upload / Save, close GTA VI on the PS5 and click Send back. Under Save a copy on this computer you can also write a PS5 file, a PS5 container, or an Xbox zip (Save Game Data and Save Game Header) for a PC build or a tool that copies saves to an Xbox. The full guide is in docs/GUIDE.md.'],
  ['stuck', 'A job seems stuck',
    'The engine reports each stage here. If a transfer stops answering, choose Cancel, check that the console still answers on the Connect tab, and try again. A save already written back stays written.'],
  ['language', 'Language',
    'The app follows the language picked at the top of the page and remembers it. Names from the game stay as the game writes them. Translations were made with AI help, so corrections are welcome.'],
  ['terms', 'Terms of use',
    'Unlocked Garage is provided as is, without warranty, and you use it entirely at your own risk. Editing a save can corrupt it, break story progress or make the game refuse it. Keep your own backups, check every edited save in the game, and do not use it to cheat in multiplayer or break the law. The full terms are in TERMS.md.'],
  ['privacy', 'What leaves this computer',
    'The editor runs on this computer. The only network traffic is with Garlic SaveMgr on your own PS5, and the one optional download of the key file from GitHub when you ask for it. Nothing is sent to Unlocked Garage or anyone else.'],
  ['credits', 'Credits and licence',
    'Unlocked Garage is a fan-made tool, not made, approved or endorsed by Rockstar Games or Take-Two Interactive. GTA VI artwork and names belong to Rockstar Games. Unlocked Garage is a fork of Save Garage by NotHGM, and is free software under the GNU GPL v3, with the additional terms in NOTICE.'],
];

export function HelpScreen() {
  const s = useStore();
  return html`<${Section} title="HELP" blurb="How Unlocked Garage works, what each label means, and what to do when a step goes wrong.">
    <${Group} title=${T('TOPICS')}>
      ${TOPICS.map(([id, label, text]) => html`<${Row} key=${id} label=${T(label)}
        desc=${T(text)} value=${T('Read')}
        onClick=${() => s.showDetail({title: T(label), text: T(text)})} />`)}
    <//>
    <${Group} title=${T('ABOUT')}>
      <${Row} label=${T('Version')} value=${s.state?.version || ''} desc=${T('The version of the engine and page open now.')} />
      <${Row} label=${T('The PS5 connection')} value=${s.state?.console?.host || T('Not connected')} desc=${T('Garlic SaveMgr on the console does the encryption. Unlocked Garage keeps only the address.')} />
      <${Row} label=${T('Credits')} desc=${T('The projects and people this editor is built on, kept from Save Garage.')} value=${T('Read')}
        onClick=${() => s.showDetail({title: T('Credits'), text: T('Unlocked Garage is a fork of Save Garage by NotHGM (github.com/NotHGM/save-garage). Save Garage started from gta6-save-editor by CoreyLyu76, and builds on Garlic SaveMgr by earthonion, gta6-ps5-to-victory by Noamb15 (MIT), the gta6-hash-database by NotHGM (MIT), GTAVIMap data by jeanropke, GTA-VI-61-CheatCodes-Unlocker by EizoVoid, the Lucide and Simple Icons sets, and the Archivo and Onest fonts. The full credits, with every contributor, are in CREDITS.md and NOTICE.')})} />
    <//>
  <//>`;
}
