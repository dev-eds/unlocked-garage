# The Unlocked Garage page

The editor page is a React app. It is loaded straight from this folder by `engine/app.py`: there is **no build step and
no npm install**. React, ReactDOM and htm are vendored in `vendor/`, and the page's own modules are plain ES modules.

```
index.html          the shell: the icon sprite and the scripts
styles.css          the settings-style design: purple dusk, tabs, rows, slider, detail pane
i18n.js             the translations (the React page reads window.SGI18N.tr while it renders)
app/
  main.js           starts React
  App.js            picks the screen for the selected tab
  store.js          the open download, the picked save, the draft edits, the API cache
  api.js            the local JSON API
  components.js     the shell and the controls: tabs, rows, toggles, sliders, detail pane
  meta.js           tab names, icons and the text each screen opens with
  lib.js            formatting and translation helpers
  job.js            download, save and send-back progress
  screens/          one module per screen
    connect.js download.js overview.js ammo.js consumables.js wardrobe.js garage.js stats.js
    completion.js world.js teleport.js allstats.js savedata.js trophies.js fix.js send.js help.js
```

## The layout

The page follows the game's settings screen:

- a category tab bar under the wordmark (the tabs scroll sideways on a narrow window);
- one settings list on the left, with its own scrollbar;
- the selected row's explanation on the right;
- round-button prompts at the bottom: reset, save, back.

A row is white from the left and fades out to the right when it is selected (hover, focus, or tapped). Values are written
straight into the row: a number, a switch, a slider, a chooser or a small action button.

## Editing

Every change is kept in a draft until **Save edits** is chosen:

- money and ammo name the row they replace (`inv`, `idx`) and its old value;
- stats name the group, row, base, qualifier and owner;
- the World and Completion tabs keep one choice per part;
- Wardrobe, Garage and the other lists keep the ids they add.

The store turns the draft into the `POST /api/patch` body and watches `state.job` until the engine has finished. The
engine still does all the checking, writing and encrypting; the page never touches a save byte itself.

## Adding a screen

1. Add its tab to `SECTION_META` and `EDIT_TABS` in `app/meta.js`.
2. Add a module under `app/screens/` that returns a `<Section>` with `<Group>` and `<Row>` children.
3. Add it to `SCREENS` in `app/App.js`.

Text shown in the page is English source text. `T()` looks it up in `i18n/<language>.json`; names from the game are left
as the game writes them. Use `sentence()` for a heading written in capitals so the translation key stays readable.

## Vendor

`vendor/react` and `vendor/react-dom` are the upstream UMD production builds (MIT); `vendor/htm` is the upstream UMD
build (Apache-2.0). They are kept here so a checkout runs without Node. `vendor/three` (MIT) and
`vendor/meshoptimizer` (MIT) draw and decode the 3D views. Each folder carries its own `LICENSE`; the full list is in
[`THIRD-PARTY-NOTICES.md`](../THIRD-PARTY-NOTICES.md) and [`LICENSES`](../LICENSES/README.md).
