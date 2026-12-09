# The Tauri app

Unlocked Garage runs as a Tauri 2 app: a native window that shows the editor without a browser and without a terminal. The
engine is unchanged — the same local HTTP service and the same page — so every feature and every test still applies.

```
┌────────────────────────────── Save Garage (Tauri) ──────────────────────────────┐
│  splash (src-tauri/frontend)  ──►  http://127.0.0.1:<free port>/  (the page)     │
│                                                                                 │
│  Rust shell ── spawns ──► savegarage-engine (PyInstaller sidecar, engine/main.py)│
│      │                        env: SAVEGARAGE_DESKTOP=1, _NO_BROWSER=1,          │
│      │                             _PORT=<free>, _HOST=127.0.0.1,                │
│      └── stdin pipe ────────────►   _LIFELINE=stdin (dies with the app)          │
└─────────────────────────────────────────────────────────────────────────────────┘
```

- The shell picks a free loopback port, so it never collides with a dev server or another copy.
- The window opens a small splash (`src-tauri/frontend/index.html`) while the engine unpacks and starts, then loads the
  editor from the engine. The page's own `fetch('/api/…')` calls are same-origin and unchanged.
- Closing the window, quitting, or the engine exiting ends the other side: the engine gets its stdin closed (its
  lifeline) and is killed, and if the engine goes away the window closes.
- `SAVEGARAGE_DESKTOP=1` keeps data in the per-user folder and shows the page's own **Quit** button, as the desktop
  builds did.

## Run it while developing

```sh
cd src-tauri
cargo run
```

The packaged engine is bundled as the `engine/` resource (built from `engine-res/`, see below). With no bundled engine
next to the dev executable, the shell runs the checkout's engine with Python instead: `python engine/main.py`. Point it
elsewhere if needed:

```bat
set SAVEGARAGE_PYTHON=C:\path\to\python.exe
:: or any engine executable:
set SAVEGARAGE_ENGINE=C:\path\to\savegarage-engine.exe
```

## Build the installers

1. Build the engine sidecar into `src-tauri/engine-res/`:

   ```bat
   scripts\build_engine_windows.bat          :: Windows
   ```
   ```sh
   bash scripts/build_engine_unix.sh         # macOS, Linux
   ```

   It needs `pip install -r requirements.txt pyinstaller`.

2. Bundle:

   ```sh
   cargo install tauri-cli --version "^2"    # once
   cd src-tauri
   cargo tauri build
   ```

   Products land in `src-tauri/target/release/bundle/` (MSI/NSIS on Windows, `.dmg`/`.app` on macOS, deb/rpm/AppImage on
   Linux). Plain `cargo build --release` builds the executable without installers.

   `cargo tauri build` refuses to bundle a missing resource, so run step 1 first. The dev fallback (Python) exists only in
   debug builds; a release build without an engine shows the splash's error message instead.

## Files

| Path | What |
|---|---|
| `src-tauri/Cargo.toml` | the Rust shell, Tauri 2 |
| `src-tauri/tauri.conf.json` | app id, no config windows (the window is created in code), icons, the `engine/` resource |
| `src-tauri/src/main.rs` | free port, engine spawn, splash → editor, lifeline, shutdown |
| `src-tauri/frontend/` | the splash page (no scripts beyond a reload button) |
| `src-tauri/icons/` | the app icons, from `assets/` |
| `src-tauri/engine-res/` | the engine sidecar, built there by the scripts (not committed) |
| `scripts/build_engine_windows.bat`, `scripts/build_engine_unix.sh` | build that sidecar |

The old PyInstaller window builds (`scripts/build_windows.bat`, `build_macos.sh`, `build_linux.sh`) still work and are
unchanged; the Tauri app is the native alternative to them.

## Updates

The engine's self-updater is **not started** in this fork: the update thread is never launched, and the app never asks
GitHub for a release or replaces its own files. That prevents a Tauri bundle from pulling an upstream Save Garage build
over the files the bundle owns. Ship new versions by publishing your own installer or portable folder; the app shows its
version on the Help tab. The update code and endpoints remain in the tree for reference and for anyone who deliberately
re-enables them. If you do, turn automatic updates off (`"autoUpdate": false` in the data folder's `config.json`) or point
the engine at your own `update.json` release.
