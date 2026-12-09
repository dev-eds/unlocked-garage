// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
import { html } from './html.js';
import { AppProvider, useStore } from './store.js';
import { Shell } from './components.js';
import { ConnectScreen } from './screens/connect.js';
import { DownloadScreen } from './screens/download.js';
import { OverviewScreen, MoneyScreen } from './screens/overview.js';
import { AmmoScreen } from './screens/ammo.js';
import { ConsumablesScreen } from './screens/consumables.js';
import { WardrobeScreen } from './screens/wardrobe.js';
import { GarageScreen } from './screens/garage.js';
import { StatsScreen } from './screens/stats.js';
import { CompletionScreen } from './screens/completion.js';
import { WorldScreen } from './screens/world.js';
import { TeleportScreen } from './screens/teleport.js';
import { AllStatsScreen } from './screens/allstats.js';
import { SaveDataScreen } from './screens/savedata.js';
import { TrophiesScreen } from './screens/trophies.js';
import { FixScreen } from './screens/fix.js';
import { SendScreen } from './screens/send.js';
import { HelpScreen } from './screens/help.js';
import { T } from './lib.js';

const SCREENS = {
  connect: ConnectScreen,
  download: DownloadScreen,
  overview: OverviewScreen,
  money: MoneyScreen,
  ammo: AmmoScreen,
  consumables: ConsumablesScreen,
  wardrobe: WardrobeScreen,
  garage: GarageScreen,
  stats: StatsScreen,
  completion: CompletionScreen,
  world: WorldScreen,
  teleport: TeleportScreen,
  all: AllStatsScreen,
  data: SaveDataScreen,
  trophies: TrophiesScreen,
  fix: FixScreen,
  send: SendScreen,
  help: HelpScreen,
};

function Closed() {
  return html`<div className="sg-closed">
    <div className="sg-closed-card">
      <h1>${T('UNLOCKED GARAGE HAS CLOSED')}</h1>
      <p>${T('You can close this tab.')}</p>
    </div>
  </div>`;
}

function Current() {
  const s = useStore();
  if (s.closed) return html`<${Closed}/>`;
  const Screen = SCREENS[s.tab] || ConnectScreen;
  return html`<${Shell}>${s.state ? html`<${Screen}/>` : html`<div className="sg-loading"><span className="sg-spinner"></span><span>${T('Starting Unlocked Garage\u2026')}</span></div>`}<//>`;
}

class Boundary extends window.React.Component {
  constructor(props) {
    super(props);
    this.state = {error: null};
  }
  static getDerivedStateFromError(error) {
    return {error};
  }
  componentDidCatch(error, info) {
    console.error('Unlocked Garage UI error', error, info);
  }
  render() {
    if (this.state.error) {
      return html`<div className="sg-closed"><div className="sg-closed-card">
        <h1>${T('THE PAGE HIT A PROBLEM')}</h1>
        <p>${String(this.state.error.message || this.state.error)}</p>
        <button type="button" className="sg-btn primary" onClick=${() => location.reload()}>${T('Reload')}</button>
      </div></div>`;
    }
    return this.props.children;
  }
}

export function App() {
  return html`<${Boundary}><${AppProvider}><${Current}/><//><//>`;
}
