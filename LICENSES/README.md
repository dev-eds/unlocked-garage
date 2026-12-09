# Licence texts included with Unlocked Garage

Unlocked Garage itself is licensed under **GNU GPL version 3 only** (see `../LICENSE`) with the additional terms in
`../NOTICE`. This folder keeps the full licence texts for the third-party components the app bundles, so a copy of the
app or its installers carries the notices those licences require.

| File | Component | Licence |
|---|---|---|
| `Apache-2.0.txt` | htm, Tauri, cryptography (the Apache option), and other Apache-2.0 components | Apache License 2.0 |
| `BSD-3-Clause-cryptography.txt` | cryptography (the BSD option) | BSD 3-Clause |
| `BSD-3-Clause-psutil.txt` | psutil | BSD 3-Clause |
| `Python-2.0.txt` | Python runtime bundled by PyInstaller | Python Software Foundation License 2.0 |
| `cryptography-NOTICE.txt` | cryptography's own notice | Apache-2.0 / BSD-3-Clause |
| `MIT.txt` | React, ReactDOM, three.js, meshoptimizer, Tauri (the MIT option) and other MIT components | MIT |

The vendored browser libraries carry their own copyright lines and full licence files next to the code:

- `ui/vendor/react/LICENSE` and `ui/vendor/react-dom/LICENSE` (MIT, Meta)
- `ui/vendor/htm/LICENSE` (Apache-2.0)
- `ui/vendor/three/LICENSE` (MIT, three.js authors)
- `ui/vendor/meshoptimizer/LICENSE.md` (MIT, Arseny Kapoulkine)

Fonts and icons keep their licences in `ui/fonts/Archivo-OFL.txt`, `ui/fonts/Onest-OFL.txt` and
`ui/icons-LICENSE.txt`. The artwork, screenshots and game data are not covered by the GPL; see `../NOTICE` and
`../CREDITS.md`.

The authoritative list of components, versions and what each is used for is in `../THIRD-PARTY-NOTICES.md`.
