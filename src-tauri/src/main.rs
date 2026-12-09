// Unlocked Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
//!
//! Tauri shell for Unlocked Garage. The editor and its engine are the same as ever: a local HTTP service on this
//! computer (engine/app.py) and the page it serves. This shell starts that service as a sidecar, shows it in a native
//! window, and ends it with the app, so there is no browser and no terminal.
//!
//! The engine is started on a free loopback port with SAVEGARAGE_DESKTOP=1 (data in the user's folder),
//! SAVEGARAGE_NO_BROWSER=1 and SAVEGARAGE_LIFELINE=stdin (it exits when this process closes its end of the pipe,
//! however the app ends). The window shows a splash until the service answers, then loads it.
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use std::io::{Read, Write};
use std::net::{SocketAddr, TcpListener, TcpStream};
use std::path::PathBuf;
use std::process::{Child, Command, Stdio};
use std::sync::Mutex;
use std::time::{Duration, Instant};

use tauri::{Manager, RunEvent, Url, WebviewUrl, WebviewWindowBuilder, WindowEvent};

const WINDOW: &str = "main";

/// The engine process, kept so any exit path can stop it.
struct Engine(Mutex<Option<Child>>);

/// One copy at a time: the app holds the app's usual port (7283) while it runs. Two copies would share the same
/// data folder and write over each other's sessions.
struct InstanceLock(#[allow(dead_code)] TcpListener);

fn main() {
    tauri::Builder::default()
        .setup(|app| {
            let splash = WebviewWindowBuilder::new(app, WINDOW, WebviewUrl::App("index.html".into()))
                .title("Unlocked Garage")
                .inner_size(1180.0, 780.0)
                .min_inner_size(900.0, 560.0)
                .center()
                .build()?;

            match TcpListener::bind(("127.0.0.1", 7283)) {
                Ok(lock) => {
                    app.manage(InstanceLock(lock));
                }
                Err(_) => {
                    splash_message(
                        splash,
                        "Unlocked Garage is already running.",
                        "Close the other Unlocked Garage window and start this one again. Two copies would edit the same files.",
                        false,
                    );
                    return Ok(());
                }
            }

            // one free loopback port for this run: never collides with another copy or a dev server
            let port = free_port();
            match spawn_engine(app.handle(), port) {
                Ok(child) => {
                    app.manage(Engine(Mutex::new(Some(child))));
                    let handle = app.handle().clone();
                    std::thread::spawn(move || wait_then_show(handle, port));
                }
                Err(e) => splash_message(splash, "The editor engine couldn't start.", &e, true),
            }
            Ok(())
        })
        .on_window_event(|window, event| {
            if matches!(event, WindowEvent::CloseRequested { .. }) {
                stop_engine(window.app_handle());
            }
        })
        .build(tauri::generate_context!())
        .expect("Unlocked Garage: could not build the app")
        .run(|app, event| {
            if matches!(event, RunEvent::Exit | RunEvent::ExitRequested { .. }) {
                stop_engine(app);
            }
        });
}

/// A port nothing is listening on right now. The engine binds it immediately after, on loopback only.
fn free_port() -> u16 {
    TcpListener::bind(("127.0.0.1", 0))
        .and_then(|l| l.local_addr())
        .map(|a| a.port())
        .unwrap_or(7283)
}

/// The engine to run, and its arguments: the packaged sidecar when it is there (bundled as the `engine/` resource, or
/// beside this executable), else, in development, the Python checkout.
fn engine_program(app: &tauri::AppHandle) -> Result<(PathBuf, Vec<PathBuf>), String> {
    if let Ok(path) = std::env::var("SAVEGARAGE_ENGINE") {
        return Ok((PathBuf::from(path), Vec::new()));
    }

    let exe_name = if cfg!(windows) {
        "savegarage-engine.exe"
    } else {
        "savegarage-engine"
    };
    let mut candidates: Vec<PathBuf> = Vec::new();
    if let Ok(dir) = app.path().resource_dir() {
        candidates.push(dir.join("engine").join(exe_name));
        candidates.push(dir.join(exe_name));
    }
    if let Ok(exe) = std::env::current_exe() {
        if let Some(dir) = exe.parent() {
            candidates.push(dir.join("engine").join(exe_name));
            candidates.push(dir.join(exe_name));
        }
    }
    for path in candidates {
        if path.is_file() {
            return Ok((path, Vec::new()));
        }
    }

    #[cfg(debug_assertions)]
    {
        let root = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("..");
        let main_py = root.join("engine").join("main.py");
        if main_py.is_file() {
            let python =
                std::env::var("SAVEGARAGE_PYTHON").unwrap_or_else(|_| "python".to_string());
            return Ok((PathBuf::from(python), vec![main_py]));
        }
    }

    Err(format!(
        "Unlocked Garage's engine ({exe_name}) is missing. Build it with scripts/build_engine_windows.bat \
         (or build_engine_unix.sh), or set SAVEGARAGE_ENGINE to its path."
    ))
}

/// Start the engine on `port` and keep its standard input: the pipe is the lifeline that ends it with this app.
fn spawn_engine(app: &tauri::AppHandle, port: u16) -> Result<Child, String> {
    let (program, args) = engine_program(app)?;
    let mut cmd = Command::new(&program);
    cmd.args(&args)
        .env("SAVEGARAGE_PORT", port.to_string())
        .env("SAVEGARAGE_HOST", "127.0.0.1")
        .env("SAVEGARAGE_DESKTOP", "1")
        .env("SAVEGARAGE_NO_BROWSER", "1")
        .env("SAVEGARAGE_LIFELINE", "stdin")
        .stdin(Stdio::piped())
        .stdout(Stdio::null())
        .stderr(if cfg!(debug_assertions) {
            Stdio::inherit()
        } else {
            Stdio::null()
        });
    #[cfg(windows)]
    {
        use std::os::windows::process::CommandExt;
        cmd.creation_flags(0x08000000); // CREATE_NO_WINDOW: no console flashes beside the window
    }
    let child = cmd
        .spawn()
        .map_err(|e| format!("{}: {e}", program.display()))?;
    eprintln!(
        "Save Garage: engine started (pid {}), port {port}",
        child.id()
    );
    Ok(child)
}

/// Wait for the service, then load it into the window. A one-file engine unpacks on first start, so give it time.
fn wait_then_show(app: tauri::AppHandle, port: u16) {
    let deadline = Instant::now() + Duration::from_secs(120);
    while Instant::now() < deadline {
        if engine_answers(port) {
            eprintln!("Unlocked Garage: engine ready on http://127.0.0.1:{port}/");
            if let Some(window) = app.get_webview_window(WINDOW) {
                if let Ok(url) = Url::parse(&format!("http://127.0.0.1:{port}/")) {
                    let _ = window.navigate(url);
                }
                follow_engine(app, port);
            }
            return;
        }
        std::thread::sleep(Duration::from_millis(250));
    }
    if let Some(window) = app.get_webview_window(WINDOW) {
        splash_message(window, "The editor engine is taking too long to start.",
                       "Close Save Garage and start it again. If it keeps happening, check that its files are complete.", true);
    }
}

/// Put a message on the splash. It runs after a short wait, because the page may still be loading when the engine's
/// start is decided; the splash shows it under the spinner.
fn splash_message(window: tauri::WebviewWindow, state: &str, detail: &str, retry: bool) {
    let quote = |text: &str| {
        text.replace('\\', "\\\\")
            .replace('\'', "\\'")
            .replace('\n', "\\n")
    };
    let js = format!(
        "document.getElementById('state').textContent = '{}';\
         document.getElementById('detail').textContent = '{}';\
         document.getElementById('detail').hidden = false;\
         document.getElementById('retry').hidden = {};",
        quote(state),
        quote(detail),
        !retry
    );
    std::thread::spawn(move || {
        std::thread::sleep(Duration::from_millis(400));
        let _ = window.eval(&js);
    });
}

/// After the page is shown, exit the app if the engine has gone (its own Quit button, a crash, an update restart):
/// a dead engine behind a broken page helps nobody.
fn follow_engine(app: tauri::AppHandle, port: u16) {
    std::thread::spawn(move || {
        let mut misses = 0;
        loop {
            std::thread::sleep(Duration::from_secs(1));
            if engine_process_ended(&app) {
                app.exit(0);
                return;
            }
            if engine_answers(port) {
                misses = 0;
            } else if misses >= 3 {
                app.exit(0);
                return;
            } else {
                misses += 1;
            }
        }
    });
}

/// Whether the engine process this shell started has exited.
fn engine_process_ended(app: &tauri::AppHandle) -> bool {
    let Some(state) = app.try_state::<Engine>() else {
        return false;
    };
    let mut guard = match state.0.lock() {
        Ok(g) => g,
        Err(_) => return false,
    };
    match guard.as_mut() {
        Some(child) => matches!(child.try_wait(), Ok(Some(_)) | Err(_)),
        None => true,
    }
}

/// Whether the service answers /api/state. A bare HTTP/1.1 request keeps this shell free of an HTTP stack.
fn engine_answers(port: u16) -> bool {
    let addr = SocketAddr::from(([127, 0, 0, 1], port));
    let Ok(mut s) = TcpStream::connect_timeout(&addr, Duration::from_millis(400)) else {
        return false;
    };
    let _ = s.set_read_timeout(Some(Duration::from_secs(2)));
    if s.write_all(b"GET /api/state HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n")
        .is_err()
    {
        return false;
    }
    // read the whole answer, so the engine finishes writing it: a client that hangs up mid-body makes the engine log
    // a reset, and this probe runs every 250 ms until the page is up
    let mut answer = Vec::new();
    let _ = s.read_to_end(&mut answer);
    answer.starts_with(b"HTTP/1.1 200") || answer.starts_with(b"HTTP/1.0 200")
}

/// End the engine. Called on close, on exit, and after the page's own Quit: harmless when it has already ended.
fn stop_engine(app: &tauri::AppHandle) {
    let Some(state) = app.try_state::<Engine>() else {
        return;
    };
    let mut guard = match state.0.lock() {
        Ok(g) => g,
        Err(_) => return,
    };
    if let Some(mut child) = guard.take() {
        let _ = child.kill();
        let _ = child.wait();
    }
}
