// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
import { html } from './html.js';
import { App } from './App.js';

(async () => {
  try {
    if (window.SGI18N?.ready) await window.SGI18N.ready;
  } catch { /* English is always there */ }
  const root = window.ReactDOM.createRoot(document.getElementById('root'));
  root.render(html`<${App}/>`);
})();
