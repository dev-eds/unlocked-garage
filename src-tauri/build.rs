fn main() {
    // A release build is what Tauri bundles: refuse to produce one without the engine sidecar, so an installer can
    // never ship a window that has nothing to talk to. Development builds fall back to the checkout's Python.
    if std::env::var("PROFILE").as_deref() == Ok("release") {
        let os = std::env::var("CARGO_CFG_TARGET_OS").unwrap_or_default();
        let name = if os == "windows" {
            "savegarage-engine.exe"
        } else {
            "savegarage-engine"
        };
        let path = std::path::Path::new("engine-res").join(name);
        if !path.is_file() {
            panic!(
                "Unlocked Garage's engine sidecar is missing: {}.\n\
                 Build it first: scripts/build_engine_windows.bat (Windows) or scripts/build_engine_unix.sh.",
                path.display()
            );
        }
    }
    tauri_build::build()
}
