// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// The tabs of the new settings-style shell. Icons are the sprite in index.html.

export const SECTION_META = {
  connect: {
    label: 'CONNECT', icon: 'pair', step: 0,
    title: 'CONNECT TO YOUR PS5',
    text: 'Run Garlic SaveMgr on the PS5 and keep it on the same home network as this computer. Unlocked Garage talks to it directly: there is no sign-in and no pairing.',
  },
  download: {
    label: 'DOWNLOAD', icon: 'download', step: 1,
    title: 'DOWNLOAD YOUR SAVES',
    text: 'Unlocked Garage reads the GTA VI story saves of the account you pick, unlocks them here, and keeps a backup of the originals on this computer before anything changes.',
  },
  overview: {
    label: 'OVERVIEW', icon: 'gauge', step: 2,
    title: 'YOUR SAVE AT A GLANCE',
    text: 'The open save, who it was saved as, the money each character carries, and what has already been changed. Pick anything on the left to edit it.',
  },
  money: {
    label: 'MONEY', icon: 'cash',
    title: 'MONEY',
    text: 'Set the bank, Family Savings and each character\u2019s cash to what the game allows. Nothing is bought and no money is spent.',
  },
  ammo: {
    label: 'AMMO', icon: 'ammo',
    title: 'GUNS AND AMMO',
    text: 'Refill every ammo type, add a gun a character is missing, or add ordinary ammo it does not carry yet. Added guns go to the car\u2019s trunk, as a bought gun does.',
  },
  consumables: {
    label: 'ITEMS', icon: 'health',
    title: 'CONSUMABLES',
    text: 'Fill Adrenaline, Zombix, Cigarettes and the Macizo Cigar to the most a character carries. A character who has none gets them too.',
  },
  wardrobe: {
    label: 'WARDROBE', icon: 'shirt',
    title: 'WARDROBE AND GEAR',
    text: 'Add clothing in every colour, makeup, hair, tattoos, phone cases and mods, weapons and parts to Lucia or Jason. Nothing is worn or fitted: do that in the game.',
  },
  garage: {
    label: 'GARAGE', icon: 'car',
    title: 'GARAGE',
    text: 'Park any of the game\u2019s cars in the free spots of a garage the save owns, change a plate, or take the tracker out of a car that came with one.',
  },
  stats: {
    label: 'STATS', icon: 'stats',
    title: 'STATS',
    text: 'Stats named the way the game\u2019s own stats screens name them, each with the maximum the game itself holds. Max all stats never lowers one.',
  },
  completion: {
    label: '100%', icon: 'checklist',
    title: 'COMPLETION',
    text: 'The game\u2019s 100% checklist, line by line. Each pick marks things found and completed the way the game records them, then works the figure out again.',
  },
  world: {
    label: 'WORLD', icon: 'world',
    title: 'WORLD',
    text: 'The time of day, health and armour, the map reveal, relationship and skills. Values are checked against the story\u2019s own limits before anything is written.',
  },
  teleport: {
    label: 'TELEPORT', icon: 'pin',
    title: 'TELEPORT',
    text: 'Where the save loads in. Put a marker on walkable ground, pick one of the named places, or type an x, y and z. Experimental: keep a backup.',
  },
  all: {
    label: 'ALL STATS', icon: 'search',
    title: 'EVERY STAT',
    text: 'Every stat in the save, searchable. Where the game\u2019s own wording is unknown, a plain description of what the stat holds is shown instead.',
  },
  data: {
    label: 'SAVE DATA', icon: 'data',
    title: 'SAVE DATA',
    text: 'Every section of the save. Any number or true/false value can be changed; text, the story flow, heists, vehicle records and the map\u2019s fog stay read-only.',
  },
  trophies: {
    label: 'TROPHIES', icon: 'trophy',
    title: 'TROPHIES',
    text: 'The PS5 trophies themselves are not editable. Set the save progress behind them, and mark the profile awards a 100% completion save holds complete.',
  },
  fix: {
    label: 'FIX', icon: 'wrench',
    title: 'FIX A PROBLEM',
    text: 'Repairs for the problems players report: a stuck shop, a broken wardrobe, a hideout that will not complete, money you cannot spend.',
  },
  send: {
    label: 'Upload / Save', icon: 'send', step: 3,
    title: 'SAVE BACK TO THE PS5',
    text: 'Save your edits, then send the edited saves back through Garlic SaveMgr. Keep GTA VI closed on the PS5 while the transfer runs.',
  },
  help: {
    label: 'HELP', icon: 'help',
    title: 'HELP',
    text: 'How Unlocked Garage works, what each label means, and what to do when a step goes wrong.',
  },
};

export const EDIT_TABS = ['overview', 'money', 'ammo', 'consumables', 'wardrobe', 'garage', 'stats',
  'completion', 'world', 'teleport', 'all', 'data', 'trophies', 'fix'];

export const ALL_TABS = ['connect', 'download', ...EDIT_TABS, 'send', 'help'];

export const STEPS = [
  ['connect', 'CONNECT'], ['download', 'DOWNLOAD'], ['overview', 'EDIT'], ['send', 'Upload / Save'],
];

export const SECTION_DEFAULTS = Object.fromEntries(Object.entries(SECTION_META)
  .map(([k, v]) => [k, {title: v.title, text: v.text}]));
