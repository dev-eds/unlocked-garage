# Third-party notices

Unlocked Garage is a fork of **Save Garage** by NotHGM. The editor, the 3D
views, the save code and most of the research are the original project's; this
fork changes the PS5 connection to **Garlic SaveMgr** and rebrands the app.
The original copyright and attribution are kept in `NOTICE`, `CREDITS.md` and
in the app's Credits view.

Unlocked Garage itself is free software under **GNU GPL version 3 only**
(`LICENSE`), with the additional terms in `NOTICE`. The components below keep
their own copyright and licences. Full licence texts are in `LICENSES/` and in
each vendored component's own folder.

## Components bundled or linked into the app

| Component | Version / copy | Licence | Where it is used |
|---|---|---|---|
| **React** | 18.3.1, `ui/vendor/react` | MIT | The page's UI |
| **ReactDOM** | 18.3.1, `ui/vendor/react-dom` | MIT | Rendering the page |
| **htm** | vendored UMD build, `ui/vendor/htm` | Apache-2.0 | JSX-like templates |
| **three.js** | 0.170.0, `ui/vendor/three` | MIT | The 3D viewer, wardrobe and garage previews |
| **meshoptimizer** | reference JavaScript decoder, `ui/vendor/meshoptimizer` | MIT | Decoding the 3D assets |
| **Python** | CPython, bundled in the engine sidecar | PSF-2.0 | The local engine |
| **cryptography** | 41 or newer, bundled in the engine sidecar | Apache-2.0 OR BSD-3-Clause | AES-CTR for the save container |
| **psutil** | 7.x, bundled in the engine sidecar | BSD-3-Clause | Network interface discovery |
| **Tauri** | 2.x, `src-tauri` | MIT OR Apache-2.0 | The Windows desktop shell |
| **Rust crates** | listed in `src-tauri/Cargo.lock` | each crate's own licence (mostly MIT or Apache-2.0) | Tauri and its dependencies |

The vendored JavaScript libraries are unmodified. Their copyright lines and
full licence files sit next to them:

- `ui/vendor/react/LICENSE` and `ui/vendor/react-dom/LICENSE`
- `ui/vendor/htm/LICENSE`
- `ui/vendor/three/LICENSE`
- `ui/vendor/meshoptimizer/LICENSE.md`

Python's licence is in `LICENSES/Python-2.0.txt`; cryptography's in
`LICENSES/Apache-2.0.txt`, `LICENSES/BSD-3-Clause-cryptography.txt` and
`LICENSES/cryptography-NOTICE.txt`; psutil's in
`LICENSES/BSD-3-Clause-psutil.txt`. `LICENSES/MIT.txt` carries the standard MIT
text, while the vendored copies keep their own copyright lines.

The Windows build uses the **Microsoft Edge WebView2** runtime that Tauri and
Windows provide; it is not redistributed inside the installer. The MSI and NSIS
installers are built by Tauri's bundler and WiX/NSIS, whose own licences apply
to the build tools, not to the app.

## Assets

| Asset | Licence / rights | Notes |
|---|---|---|
| **Archivo** and **Onest** fonts, `ui/fonts` | SIL Open Font License 1.1 | Full texts: `ui/fonts/Archivo-OFL.txt`, `ui/fonts/Onest-OFL.txt` |
| **Lucide** icons, `ui/icons` | ISC | `ui/icons-LICENSE.txt` |
| **GTA VI artwork, names and screenshots**, `ui/art`, `assets` | © Rockstar Games / Take-Two Interactive | Fan-made use; not covered by the GPL. See `ui/art/CREDITS.md` |
| **3D models and car pictures** | hosted by the original project at `https://savegarage.dev/assets3d/` | Not bundled with Unlocked Garage; loaded only when a 3D view is opened |

## Ported code and data

| Project | By | Licence | What was used |
|---|---|---|---|
| **gta6-save-editor** | CoreyLyu76 | GPL-3.0 | The local service, the money editor and the original GarlicSaves client |
| **Garlic SaveMgr** | earthonion | GPL-3.0 | The PS5 HTTP API followed by `engine/garlicmgr.py` |
| **GTA-VI-61-CheatCodes-Unlocker** | EizoVoid | GPL-3.0 | The cheat-to-save mapping in `engine/cheatdata.py` |
| **gta6-ps5-to-victory** | Noamb15 | MIT | The ASAV container reader/writer in `engine/xboxsave.py` and related slot code |
| **ViceHex** | spk-c | as credited by the original project | Parts of `engine/platforms.py` adapted from `victory_save.py` |
| **SaveRift native vehicle catalog** | SaveRift contributors | Apache-2.0 | Stock vehicle part lists and configuration hashes in `engine/garagestock.py` |
| **Neon Tide** | NeonTideVI | GPL-3.0-or-later | Vehicle registration research, community part lists and police-look findings |
| **GTAVIMap** | jeanropke | Data reused with permission, subject to the game owners' rights; no code | Teleport-map place data in `ui/map/` |
| **gta6-hash-database** | NotHGM | MIT | Garment names and model links in `engine/garmentdata.py` |

`CREDITS.md` names every contributor, tester and source in more detail. If a
component is missing from this file, please open an issue so it can be added
before the next release.
