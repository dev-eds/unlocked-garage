<p align="center">
  <img src="assets/wordmark.svg" alt="Unlocked Garage" width="440">
</p>

<p align="center">
  <b>Download your GTA VI story save from your PS5 through Garlic SaveMgr on a jailbroken console, Edit and Save/Export as PS5 or XBOX format.</b>
</p>

<p align="center">
  <a href="LICENSE"><img alt="Licence: GPL-3.0" src="https://img.shields.io/badge/licence-GPL--3.0-7d2569?style=flat-square&labelColor=302b50"></a>
  <a href="docs/GUIDE.md"><img alt="Version 1.0.0" src="https://img.shields.io/badge/version-1.0.0-fa2889?style=flat-square&labelColor=302b50"></a>
  <img alt="Platforms: PS5, Xbox, VIctory and Whiplash" src="https://img.shields.io/badge/platforms-PS5%20%7C%20Xbox%20%C2%B7%20VIctory%20%C2%B7%20Whiplash-7d2569?style=flat-square&labelColor=302b50">
</p>

Unlocked Garage is a free, open-source editor for **GTA VI story-mode saves**. It keeps the editor, the 3D views,
the save code and the credits of [Save Garage](https://github.com/NotHGM/save-garage) by NotHGM, and replaces the PS5
connection with **[Garlic SaveMgr](https://github.com/earthonion/garlic-savemgr)** on your home network.

- **PS5:** read and write saves through Garlic SaveMgr. **The console must be jailbroken** to run Garlic SaveMgr and
  download or write the save. There is no pairing and no sign-in.
- **Xbox Series, VIctory and Whiplash:** read and write their save formats as files. There is no Xbox cloud
  connection: the edited files go back with the tool you use to copy saves.
- **A new settings-style page:** a React UI with a 3D wardrobe preview, car pictures and showroom previews, money,
  ammo, items, stats, the 100% checklist, the map, the save data and repairs.
- **Private by default:** the editor runs on your computer. It talks to Garlic SaveMgr on your PS5, downloads the
  optional key file only when you ask, and loads 3D assets only when you open a 3D view.
- **No self-updater:** this fork never checks GitHub for a release, never downloads one and never installs one by
  itself.

> [!IMPORTANT]
> **A jailbroken PS5 is required for the console side.** Garlic SaveMgr runs on the console as homebrew; Unlocked
> Garage cannot download or write a PS5 save on a stock console. The PC side runs normally, and Xbox, VIctory and
> Whiplash saves can be opened as files without a jailbroken PS5.

<p align="center">
  <img src="assets/screens/react/overview.webp" alt="Unlocked Garage's new Overview: the open manual save, the bank and each character's cash, and the completion progress" width="100%">
</p>

## What is new in 1.0.0

Unlocked Garage 1.0.0 is the first release of this fork.

- Garlic SaveMgr replaces PS5 Data Transfer and pairing.
- The Xbox cloud connection and sign-in are gone. The Xbox, VIctory and Whiplash **file formats** stay.
- The page is rewritten as a React app with the new layout, tabs, detail pane and 3D previews.
- A Tauri desktop shell for Windows starts the unchanged Python engine as a sidecar.
- **Save a PS5 file**, **Save a PS5 container** and **Save an Xbox copy** on **Upload / Save**.
- The self-updater, support card and update panel are disabled or removed.
- New [terms of use](TERMS.md), [third-party notices](THIRD-PARTY-NOTICES.md) and a tested
  [step-by-step guide](docs/GUIDE.md).

## Screens

<table>
  <tr>
    <td width="50%" valign="top">
      <img src="assets/screens/react/connect.webp" alt="Connect: Garlic SaveMgr on the home network, the key file and loading a save from this computer" width="100%"><br>
      <b>Connect</b> to Garlic SaveMgr, set up the key file, or open a save already on the PC.
    </td>
    <td width="50%" valign="top">
      <img src="assets/screens/react/download.webp" alt="Download: read every GTA VI save of the account and list the saves in the download" width="100%"><br>
      <b>Download</b> every story save of the account, with a backup of the originals.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="assets/screens/react/money.webp" alt="Money: bank and cash for Lucia and Jason, with Max controls" width="100%"><br>
      <b>Money</b> for the bank, savings and each character, within the game's own limits.
    </td>
    <td width="50%" valign="top">
      <img src="assets/screens/react/wardrobe.webp" alt="Wardrobe: clothing rows with colour swatches and the selected flannel worn by Lucia in the 3D preview" width="100%"><br>
      <b>Wardrobe</b> with colour swatches and a 3D preview, including <b>On Lucia</b> / <b>On Jason</b>.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="assets/screens/react/upload-save.webp" alt="Upload / Save: edits ready to send, the Xbox, PS5 file and PS5 container copy buttons, and the saved change" width="100%"><br>
      <b>Upload / Save</b>: send the edited saves back, or write a copy for this PC or an Xbox.
    </td>
    <td width="50%" valign="top">
      <img src="assets/screens/react/help.webp" alt="Help: the in-app guide topic for loading a save from the PS5 and saving a copy, plus terms of use" width="100%"><br>
      <b>Help</b> carries the short guide, the labels, privacy, terms and credits.
    </td>
  </tr>
</table>

## What you can edit

| Tab | What it does |
|---|---|
| **Overview** | The open save, the money each character carries, completion and the edits waiting to be saved |
| **Money** | Bank, Family Savings, cash and the experimental amounts, within the game's own limits |
| **Ammo** | Every ammo type, missing guns and ordinary ammo a character does not carry yet |
| **Items** | Adrenaline, Zombix, cigarettes, cigars and the other consumables a character carries |
| **Wardrobe** | Clothes, colours, makeup, hair, tattoos, phone cases, weapons and parts, with thumbnails and a 3D preview |
| **Garage** | The game's cars, free garage spots, plates, trackers and showroom pictures |
| **Stats** | The game's own stats, each with the maximum the game holds |
| **100%** | The completion checklist, line by line, with the resulting figure |
| **World** | Time, health, armour, map reveal, relationships and skills |
| **Teleport** | Where the save loads in, with the map and named places |
| **All Stats** | Every stat in the save, searchable |
| **Save Data** | Every section of the save; numbers and booleans can be changed |
| **Trophies** | The save progress behind the trophies and the profile awards |
| **Fix** | Repairs for stuck shops, wardrobes, levels and other reported problems |
| **Upload / Save** | Save your edits, send them back, or write a PC/Xbox copy |

Some options are marked **experimental**: they are built from game-written saves but have not been confirmed on a
PS5. Keep a backup and test one change at a time.

## Quick start

1. **Start Garlic SaveMgr on the jailbroken PS5** and note the address it shows (`http://<PS5-IP>:8082`).
2. **Open Unlocked Garage.** The Windows installer opens it in its own window. From source, run
   `python engine/main.py --open`; the page opens at `http://127.0.0.1:7283`.
3. **Connect.** On **CONNECT**, click **Find consoles**, or type the address and click **Connect**.
4. **Set up the key file** on the same tab: **Download the key file** or **Load the file myself**.
5. **Download.** Save in GTA VI first (a manual slot is safer than the Autosave), return to the PS5 home screen,
   then click **Download** on the **DOWNLOAD** tab and **Edit** the save.
6. **Edit and save.** Change what you want, click **Save edits** on **Upload / Save**, then **Send back** with GTA VI
   closed on the console.

The full tutorial, with the PC copy, Xbox port, restore and troubleshooting, is in **[docs/GUIDE.md](docs/GUIDE.md)**.

> **Back up first.** Editing a save can break it. Keep the original and test the edited save in the game before you
> change more. Use Unlocked Garage **as is** and **at your own risk**; see [TERMS.md](TERMS.md).

## Tutorial: PS5 to PC and back

### Load a save from the PS5

1. Start **Garlic SaveMgr** on the **jailbroken PS5** and keep it on the same home network as the computer.
2. In GTA VI, save to a **manual slot** if you can, then go to the PS5 home screen.
3. On **CONNECT**, click **Find consoles**. If nothing is found, type the address and click **Connect**.
4. Set up the **key file** if the panel says it is missing.
5. On **DOWNLOAD**, click **Download**. If more than one account or GTA VI copy has saves, pick the right one.
6. Click **Edit** next to the save. The app keeps a backup of the original before anything changes.
7. Make your changes and click **Save edits** on **Upload / Save**.
8. Close GTA VI on the PS5, then click **Send back**. Load the save in the game to check it.

### Save a copy on the PC

- The app automatically keeps the originals and the edited saves in its data folder:
  `%LOCALAPPDATA%\SaveGarage` on Windows, `~/Library/Application Support/SaveGarage` on macOS,
  `${XDG_DATA_HOME:-~/.local/share}/SaveGarage` on Linux, or `data/` when run from a checkout.
- For an explicit copy, use **Save a PS5 file** or **Save a PS5 container** under **SAVE A COPY ON THIS COMPUTER**
  on **Upload / Save**. Save your edits first; the copy comes from the saved version.
- To reopen a copy, use **Load a save from this computer** on **CONNECT**.

### Xbox port

1. Copy the Xbox save to this computer with the tool you normally use: an Xbox cloud-save folder, a
   **Save Game Data** file, or a zip of one.
2. On **CONNECT**, use **Load a save from this computer** and choose the file, folder or zip.
3. Set up the key file if the save is encrypted, choose the save, edit it and click **Save edits**.
4. On **Upload / Save**, click **Save an Xbox copy**. You get `SARC0003-xbox.zip` with
   `SARC0003/Save Game Data` and `SARC0003/Save Game Header`.
5. Put those files back with the same tool. Unlocked Garage has **no Xbox cloud connection** and cannot upload to a
   retail Xbox by itself. Keep the original until the edited save loads.

The engine also writes VIctory and Whiplash formats through `/api/platform/export` (`docs/API.md`); the React page's
buttons currently cover Xbox and PS5 files.

### Put an original back

- One save: **Upload / Save > SAVED EDITS IN THIS DOWNLOAD > Put the original back**.
- The whole download: open an earlier download from **CONNECT > EARLIER DOWNLOADS**, or copy the `orig` folder back.
- A backup: **CONNECT > Load a save from this computer**, then choose the backup.

## Supported saves

| Platform | Read | Write | How it goes back |
|---|---|---|---|
| **PS5** (PPSA01547, PPSA38500, PPSA29660) | Yes | Yes | Garlic SaveMgr on a **jailbroken** console, over the home network |
| **Xbox Series** | Yes | Yes | `Save Game Data` + `Save Game Header`, copied by your own tool |
| **VIctory** | Yes | Via the API (`/api/platform/export`) | VIctory import zip or slot folder |
| **Whiplash** | Yes | Via the API (`/api/platform/export`) | Whiplash backup or slot folder |

Xbox, VIctory and Whiplash support is experimental and not tested on every game build. Keep a backup.

## Privacy

- The editor, the decryption and the re-encryption run on **your computer**.
- The only traffic is to **Garlic SaveMgr on your PS5**, the optional **key file** download from GitHub when you
  click it, and the 3D assets from `https://savegarage.dev/assets3d/` when a 3D view is opened.
- There is no account, sign-in, pairing, telemetry, advertising or Xbox cloud connection.
- Saves, backups, key values and the console address stay in the app's data folder. Remove personal data before
  posting a log or a save in public.
- No update check runs: the self-updater is not started in this fork.

## Install and build

### Windows installer

The Tauri build produces:

- `src-tauri/target/release/bundle/msi/Unlocked Garage_1.0.0_x64_en-US.msi`
- `src-tauri/target/release/bundle/nsis/Unlocked Garage_1.0.0_x64-setup.exe`

The installers are unsigned, so SmartScreen may warn. The NSIS setup is the per-user install; the MSI may ask for
administrator rights. If Windows Firewall asks, allow it on **private networks** so it can reach Garlic SaveMgr.

### From source

Requirements: Python 3.9 or newer: `cryptography` and `psutil` (see `requirements.txt`). No npm install is needed;
React, ReactDOM, htm, three.js and meshoptimizer are vendored in `ui/vendor`.

```sh
python -m pip install -r requirements.txt
python engine/main.py --open
```

The page opens at `http://127.0.0.1:7283`. To build the Windows sidecar and installers:

```bat
scripts\build_engine_windows.bat
cd src-tauri
cargo tauri build
```

Other build scripts are in `scripts/` (`build_linux.sh`, `build_macos.sh`, `build_engine_unix.sh`,
`package_release.sh`). The Tauri app starts the engine on a free loopback port with `SAVEGARAGE_LIFELINE=stdin` and
keeps a single-instance lock on port `7283`.

## Project layout

```
engine/        the local Python service: saves, checks, edits, encryption
  garlicmgr.py   the Garlic SaveMgr client
  app.py         the JSON API and the page server
  xboxsave.py    the ASAV container, including the Xbox format
ui/            the React page
  app/screens/   one module per tab
  app/view3d.js  the wardrobe and car previews
  vendor/        React, htm, three.js, meshoptimizer
ui/viewer3d.js, ui/garage3d.js, ui/quality3d.js
src-tauri/     the Windows desktop shell and installer config
docs/          GUIDE.md, API.md, TAURI.md and the research notes
tests/         the Python test suite
LICENSES/      full third-party licence texts
```

## Notes and limitations

- **Autosave:** the game overwrites the Autosave as soon as it saves again. Edit a manual save if you want the change
  to stick, or start with **Continue** and load nothing else first.
- **PS Plus cloud:** turn off auto-sync for GTA VI before a send-back, or the older cloud copy can come back.
- **Experimental edits:** a car or outfit the game has never written may not load. Keep the original.
- **No self-updater:** update by running a newer installer, replacing the portable folder or rebuilding from source.
- **No Xbox cloud:** the app cannot download or upload an Xbox save by itself; that is deliberate.

## Credits, licence and terms

Unlocked Garage is a fork of **Save Garage** by [NotHGM](https://github.com/NotHGM). The original editor, the 3D
views, the save research and most of the credits are theirs. This fork keeps that attribution and adds its own changes
under the same licence.

- **Attribution:** "Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)".
- **Credits:** every project, contributor, tester and artwork source is in [CREDITS.md](CREDITS.md).
- **Licence:** GNU GPL version 3 only ([LICENSE](LICENSE)), with the additional terms in [NOTICE](NOTICE).
- **Third-party components:** React, ReactDOM, htm, three.js, meshoptimizer, Python, cryptography, psutil and Tauri,
  with their full texts, are listed in [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) and [LICENSES](LICENSES/README.md).
- **Terms of use:** provided **"as is"**, without warranty, used **entirely at your own risk**. See [TERMS.md](TERMS.md).
- **Not affiliated** with Rockstar Games, Take-Two Interactive, Sony Interactive Entertainment or Microsoft. GTA VI,
  PlayStation, Xbox and other names belong to their owners. Use it on your own single-player saves.

## Contributing and security

- **Problems and ideas:** open an issue on the repository where you got this build. Never attach a save file: it
  contains account and progress data.
- **Security problems:** do not open a public issue. Use the repository's **Security > Report a vulnerability** form
  and say which version and how to reproduce it.
- **Pull requests:** one topic each, story mode only, with the tests you ran and whether the change was checked on a
  console. [CONTRIBUTING.md](CONTRIBUTING.md) has the full rules.

Unlocked Garage is not made, approved or endorsed by Rockstar Games or Take-Two Interactive. Keep your backups, and
have fun.
