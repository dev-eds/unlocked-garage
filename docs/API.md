# Local API

Save Garage serves its web UI and a JSON API from the same address, `http://127.0.0.1:7283` by default. Requests
are accepted only from allowed client networks (this computer by default) with a matching `Host` header, and POST
bodies are JSON (the [Xbox save](#xbox-saves-experimental-not-tested-on-an-xbox-yet) endpoints also take raw files). Long tasks run in the background: a POST returns at once and progress appears in `state.job`.

A desktop app (the Windows or macOS program that shows the UI in its own window) starts the engine on a random port
with `SAVEGARAGE_DESKTOP=1`, `SAVEGARAGE_NO_BROWSER=1`, `SAVEGARAGE_PORT`, `SAVEGARAGE_TOKEN` (32 to 128 of `A-Z a-z
0-9 - _`) and `SAVEGARAGE_SHELL` (`<platform>/<version>`). With a token, every request must carry it: as the
`X-SaveGarage-Token` header, or as the cookie `sg_session_<port>`, which `GET /?sg_token=<token>` sets (`HttpOnly`,
`SameSite=Strict`) before it answers `303` to `/`. Requests without it get `403` `{"error": "forbidden"}` (a page
request gets a short HTML page saying the page has closed). `state.shell` names the app, or is `null`.

With `SAVEGARAGE_LIFELINE=stdin` as well (the macOS app), the engine's standard input is a pipe whose other end the
app keeps: when it closes, because the app quit, crashed or was force-quit, the engine stops its helpers and exits.
Such an engine doesn't quit by itself when no page has asked for `/api/state` for ten minutes, as other desktop
starts do: its app decides how long it runs.

## GET /api/state

The whole app state, polled about once a second by the UI.

```jsonc
{
  "console": {"url": "http://192.168.1.20:8082", "host": "192.168.1.20", "name": "PS5"} | null,   // the Garlic SaveMgr in use
  "consoleStatus": "ready",                           // "ready" when it answers, "offline", or "unconnected"
  "consoleUrl": "http://192.168.1.20:8082",           // the console's address, or null
  "hasSession": true,                                 // a save has been downloaded
  "titleCopy": {"title": "PPSA01547", "region": "europe", "several": false} | null,   // the open download's GTA VI copy:
                                                      // region from the PS5's catalogue (americas, europe, japan, asia,
                                                      // korea) or null when not known; several: GTA VI saves under
                                                      // more than one title ID on that PS5 (issue #159)
  "readyToUpload": false,                             // edits are saved and waiting to be sent
  "selectionId": "5f2c0e9a71b84d3c6a0e1f27",          // what is open: see Saves on this computer (absent before anything is)
  "localEdit": false,                                 // a decrypted file is open on its own (absent until one has been)
  "draftSession": "a41e09c2d5b7f3e8016c4d9b",         // the open download, the same across restarts (with hasSession)
  "snapshot": {"date": "20261125-074227", "sent": false, "older": false},   // the open download (not with localEdit)
  "recoveredFrom": "9b0c…", "recoveredSlot": "sdimg_SAVEDATASARC0002",        // only in a recovery copy
  "backupReady": true | false | null,                 // the backup check; null while a job runs
  "slots": [{
    "file": "sdimg_SAVEDATASARC0001",                 // or sdimg_sce_sdmemory, the autosave
    "subtitle": "Mission name",
    "items": [{"inv": 0, "idx": 384, "kind": "bank", "value": 85000, "max": 500000, "maxStacks": 9000000, "spendable": 85000,
               "stuck": 0, "boxMax": 500000, "stacks": 0, "stackCap": 100, "foreignBoxes": 0, "extraLimit": 0,
               "tier": "gold", "extraRows": 0}],
    "ammo": [{"inv": 0, "idx": 120, "type": "rifle", "label": "Assault rifle ammo", "value": 280, "full": 300, "max": 300}],
    "size": 1303232,                                  // the decrypted save's bytes (memory.dat or SARC000n)
    "sizeLimit": 2080000 | null,                      // the Autosave's limit (null for a manual save): see below
    "savedAt": "2026-11-27T14:02:34Z" | null,         // when the PS5 last wrote the save, in UTC: see below
    "modified": false,
    "editedAt": "2026-12-06T05:50:21Z" | null,        // 1.52.0: the time an edited save now carries (Load Game lists it): see below
    "recovered": false,                               // holds a file from this computer (a recovery)
    "changes": [{"kind": "bank", "from": 5000, "to": 85000}],
    "applied": {"money": [], "ammo": [], "stats": []} | null
  }],
  "job": {"id": 3, "kind": "download", "status": "running", "stage": "need_power", "needPower": true,
          "progress": {"files": 2, "total": 5} | null, "hint": null, "error": null, "wait": null, "log": [], "backup": [],
          "crypto": {}},
  "skipped": [{"file": "sdimg_SAVEDATASARC0003", "subtitle": "Mission name", "why": "damaged", "savedAt": "2026-11-23T16:50:01Z" | null}],   // story saves left out: "damaged", "decrypt", "layout" or "empty" (1.53.0)
  "users": [{"id": "1447854d", "name": "Name"}],   // the console's users, as Garlic SaveMgr lists them
  "fileCount": 11,                                    // saves of the downloaded account, all of which go back to the PS5
  "version": "1.55.0",
  "canQuit": false,                                   // true in the desktop builds
  "update": {"auto": true, "mode": "install", "why": null, "flavour": "windows", "status": "ready", "current": "1.30.0",
             "latest": "1.30.1", "error": null, "progress": null, "total": null, "checked": 1795651200, "installed": null,
             "notes": "https://github.com/NotHGM/save-garage/releases/tag/v1.30.1", "phase": null, "skip": null, "chosen": null,
             "action": "restart", "canRestart": true, "restarting": false},
}
```

`update` is the updater's state; see [Updates](#updates) below. The PS5 connection is described in
[The PS5 connection: Garlic SaveMgr](#the-ps5-connection-garlic-savemgr).

`console` is the Garlic SaveMgr in use (engine/garlicmgr.py): the console that answered a find, or the address typed on
the Connect step. `consoleStatus` is `ready` while it answers. There is no sign-in, no pairing and no key of our own: the
console does the crypto, and Save Garage keeps only the address, in `config.json` as `"garlicMgr"`.

A save's `applied` (the edits saved) and `changes` (what they changed, which the Send step lists) are kept with the
download when its edits are saved, in `mod/<file>.edits.json` and `mod/<file>.changes.json`, so a download picked up again
after a restart has both; putting the save's original back (`/api/restore`) removes them.

`size` is the save's size in bytes, and `sizeLimit` the most the Autosave (`sdimg_sce_sdmemory`) may have after an edit:
2,080,000 bytes. The Autosave goes back to the PS5 in a `chives.dat` with a fixed 2 MiB slot, and a re-pack without
compression (about 0.4% over the save) would not fit much past that, so
`/api/patch` refuses any Autosave edit whose result is bigger, with `save_autosave_too_big`. Manual saves have no such
slot, so `sizeLimit` is `null` for them.

`editedAt` (1.52.0) is set when Save edits has encrypted the save: the time its game header was given then
(app.date_edited, encsave.newer_chives), so the game lists the edited save as its newest. Before 1.52.0 an edited save
kept the time of the save it was made from, and the game took it as older than any save it wrote after it.

`savedAt` is when the PS5 last wrote the save, the time its own list of saved data shows: ISO 8601 in UTC, to the
second (the page shows it in the computer's time zone), or `null` when it isn't known (engine/savetimes.py).

- It comes from the save's `param.sfo`: `PARAMS` holds it at 0x68 as a 64-bit Unix time.
- When that can't be read, it comes from the header the PS5 sent the file with in the download: the file's
  modification time at 0xD0, kept in the entry's `manifest.json`. Both always agree, so this also gives a time to a
  save in `skipped`.
- A save Save Garage edited and sent back keeps its time. The PS5 writes it back with the time in its header, so the
  time is when the game wrote the save, not when it was edited.
- A file opened on its own has none (`null`), unless it was opened from a download on this computer.

## GET /api/slot?file=…

Editor data for one save: featured stats with the exact rows to edit, ammo, consumables and the weapons each character
carries.
For the bank, `max` is what the bank's own money boxes hold at this point in the story, which shops spend from; an edit
goes no higher unless it asks for the extra stacks (`stacks`, under `/api/patch` below). When the checking account already
has one or more of its own boxes but holds $0 (no money rows yet), it is still listed with `value: 0`, `empty: true` and
`experimental: true` (experimental, not tested on a PS5 yet); editing it adds the needed money rows under its existing own
boxes. The safehouse bed stash under `property_storage` (ten $20,000 cash boxes in game-written saves, $200,000 max) is
listed as `kind: "stash"` with `boxes`, `empty` and `experimental: true` (also experimental, not tested on a PS5 yet),
kept separate from Lucia's wallet `cash`. BuckMe's pending deposits account (`0x72151ac3` under `slotid_banks`, holding
a single `currency_cash` row at `slotid_currency` paired with the pending queue `$0x92a8e532` in `ScriptBankLedger`) is
listed as `kind: "pending"` with `chunkSize` (half the checking account's own-box `max`), `maxEntries` (100),
`entries` (active queued ledger entries), `empty` and `experimental: true` (experimental, not tested on a PS5 yet):
editing it stores the total in one inventory slot, splits the ledger queue into `Balance: -1` chunks of `chunkSize` so
each clears automatically as checking room opens up, and moves `moneyownednowbank` and `moneyownednow` by the same
delta. Its `max` is `chunkSize` times `maxEntries`; its `maxStacks` (1.52.0, experimental, not tested on a PS5) is
999,999,999: a pending change with `"stacks": true` may go up to it, queued in chunks larger than `chunkSize` (still at
most `maxEntries` of them). The game may refuse deposits above half the BuckMe limit or more than 100 entries. The game adds one own box per
BuckMe tier, and `tier` names the highest the save has: `standard` ($15,000), `silver` ($100,000), `gold` ($500,000)
or `black` ($2,000,000, the tier the game calls Premium and its own top limit: 15,000 + 85,000 + 400,000 + 1,500,000,
one money row in each box).
The game spends only a box's first row; `extraRows` counts the rows after it under the own boxes other than the
$85,000 box (third-party editors put hundreds under the Premium box, which BuckMe shows as a $1,000,000,000 limit). Any
bank edit empties them, so setting the bank to `max` makes it all spendable, and no stacks are ever added there.
`maxStacks` is the limit with
them: a $85,000 stack under the bank's $85,000 box for every inventory slot left above the 300 kept free, at most
`stackCap` (100) stacks in all, and equal to `max` when the save has no $85,000 box yet. The stacks are experimental
and may not be spendable (issue #8), and thousands of them made the game nearly freeze whenever it paid (issue #21);
stacks past the cap that a bank already has don't count, so `value` can be above `maxStacks` until it is edited.
`stacks` counts the extra stacks the bank already has, and `boxMax`, kept for compatibility, is
where new stacks would start: `max` plus $85,000 for each of them (equal to `max` without any). `stuck` is money an older
version left in Family Savings boxes under the bank (shown by BuckMe, not spendable; editing the bank moves it),
`foreignBoxes` counts those boxes and `extraLimit` is how much they add to BuckMe's limit even when empty (issue #19), and
`spendable` is the rest of `value`, extra stacks included. Without `stuck` money, a `value` above `max` is money in extra
stacks, as versions 1.26.0 to 1.30.0 wrote it, or as the experimental option wrote it since 1.30.1.
For ammo, `full` is a full load in the game (`null` where it isn't known) and `max` is the most Save Garage writes: the
full load where it's known (a PS5 cut larger amounts back to it), otherwise 9,999.
Each weapon is
`{"inv": 0, "id": "5dd5e66d", "name": "weaponspec_autorifle_assault_default", "label": "Kozlov KZ-59", "kind": "Assault rifle"}`:
`label` is what the game calls it (empty while the weapon isn't identified) and `kind` is the type of weapon when the
label doesn't say it.

`guns` lists the guns each character can be given (`null`, with the reason in `errors.guns`, when the save can't show
them): `characters`, one per character (`key` `lucia` or `jason`, `name`), with `problem` (a refusal code, below, while
no gun can be added), `items` (the inventory's Items entries) and `itemsFree` (entries left above the 300 kept free),
and three lists of verified guns: `offered` (can be added), `owned` (already there) and `left` (a grenade or sticky bomb whose
ammo the character has without the weapon, a state no save has shown, so it is left alone), plus three experimental
lists: `experimental` (additional guns from game-written default recipes, or verified recipes evidenced only for the
other character, that the character doesn't carry yet), `experimentalOwned` / `experimentalLeft`, and `copyable` (guns
the other character carries under its weapon container that this character doesn't own yet, ready to copy with their
kits and parts; each entry adds `parts`, `from`, `fromName` and `experimental: true`). Each gun is
`{"id": "5ea6e528", "name": "weaponspec_smg_heavy_default", "label": "BZI Vatra", "kind": "Heavy SMG", "rows": 11,
"thrown": false, "ammo": null, "discovered": true}`: `rows` is the inventory entries it takes, `ammo` the grenades or
sticky bombs that come with a thrown weapon, `discovered` whether the compendium lists it already. `notOffered` names,
per character, the guns seen in game saves that can't be added yet. `itemMax` (5,328) is the most Items entries Save
Garage fills one character's inventory to: the game itself wrote 4,850 for Lucia (a PS5 save after in-game weapon
purchases, in a playthrough edited before), and a save the editor filled to 5,328 loaded and played on a PS5 (xrb936,
pull request #89). `itemsFree` is what is left under it. `itemLimit` (4,095) is the size most saves stay under: an
inventory past it is over the usual size, not damaged, and the page says so. `itemReserve` (300) is kept for compatibility; only the bank's
extra stacks still keep it free.

`guns` also reports, per character, `finishes`: what could still go under the guns it has, as `{guns, variants, mods,
named, rows, rowsWithNamed}` (`variants` finishes the reference saves show, `mods` extra parts, `named` finishes the game
only names, `rows` the inventory entries they take), and, at the top level, `discover`: `{missing, missingNamedFinishes}`,
the weapon entries the compendium lacks. The guns edit (`guns` in the edits body) takes, besides the lists above,
`"variants": {"lucia": "all" | [gun ids], "jason": ...}` (the finishes missing under guns the character has: kit rows in
the gun's kit slot, 1, not equipped), `"mods"` (the same for extra parts under the gun's default kit), `"named": true`
(also the finishes no save shows), `"discover": true` (every weapon and finish the saves list as discovered, never a gun
no compendium lists) and `"complete": true`, all of it for both characters (every gun with a recipe, as experimental,
every finish, every extra part, everything discovered). Applying twice changes nothing; a gun whose kit rows sit in another
slot is left alone; `item_limit` and `verify_failed` refuse as for guns. The data is `engine/gunvariants.py` (hashes only),
made by `scripts/gen_gunvariants.py`.

Each character also has `legendary` (experimental): the reward and ex-con finishes (`weaponkit_*_reward_*` and
`weaponkit_*_excon_*`, such as the Little Friend W-10 and the Cursed Knife) that can still be added, and `legendaryOwned`,
the ones it already has under a gun. An entry is `{"id": "555e2464", "label": "Little Friend W-10", "gun": "241c85a2",
"gunLabel": "Wortham W-10", "name": "weaponspec_smg_micro_default", "edition": false, "gameWritten": false, "seen": true,
"withGun": false, "rows": 1, "experimental": false, "ps5Tested": true}`: `ps5Tested` when it showed up in the game on a PS5
after Save Garage added it (1.53.1: the Little Friend W-10 and Lyle's H&L .38, tested by vyriith; `experimental` is
false for those), `edition` when it is edition content (the game may only honour it on
that edition), `gameWritten` when a game-written save has shown it (else only edited saves have), `withGun` when the
character has no row of that gun, so the gun is added first by its recipe, and `rows` the inventory entries it takes.
`"legendary": {"lucia": "all" | [kit ids], "jason": ...}` in the guns edit adds each as a kit row under the character's
gun in the gun's kit slot, 1 and **equipped** (1.53.1): the kit that was in use on that gun is unequipped (several
picked for one gun: the last one is in use), its award id is appended to that character's AwardIds where the award
catalogue knows it and the save has AwardIds, and it is made equippable (state 15, as for any owned variant). The final
check lets exactly the kits unequipped this way change, and only their equipped flag. A kit the character has is
skipped; one that isn't offered refuses with `not_offered`. A kit the award catalogue puts under another gun (the
Soldier's Combat Knife) isn't offered.
**Not working yet (1.52.0):** on a PS5 a Little Friend W-10 added this way didn't show up in the game, so `guns` has
`"legendaryWorking": false`, every character's `legendary` list is empty (`legendaryOwned` still lists the found ones),
`"all"` adds nothing and a kit named by id refuses with `not_offered`. **Back in 1.53.1** (`"legendaryWorking": true`):
vyriith's PS5 test showed the kit has to be the one in use. Written equipped, the Little Friend W-10 (no award id) and
Lyle's H&L .38 (with its award id) both showed up; written unequipped, the gun stayed on its old kit.

`standout` (1.53.1, experimental): `{"active": "jason", "problem": null, "owned": 3, "weapons": [...]}`, the
65 reward and ex-con finishes of the game's award catalogue, written the way picking one up in the world writes it (vyriith's Xbox saves before
and after picking up Lyle's H&L .38, #156). `active` is the character the save was made as (null, with `problem`
`standout_character`, when the save doesn't say); `owned` counts the weapons both characters already have. An entry is
`{"id": "b45b016e", "label": "Lyle's H&L .38", "gun": "b0942fb7", "gunLabel": "Hawk & Little .38", "name":
"weaponspec_revolver_civilian_default", "award": "4d6ecbbf", "state": "ready", "ps5Tested": true, "needs": [], "rows": 2}`: `state` is
`ready`, `needs_gun` (`needs` names the characters without a row of the gun) or `layout` (the gun row holds something
other than kits). `"standout": "all" | [kit ids]` in the guns edit writes, for each character that lacks it, the kit row
under the gun in the kit's slot (equipped on `active`, its other kits on that gun unequipped; not equipped on the other
character) and the weapon's award id in the inventory's AwardIds (`$0x767f4a33`: the id appended to `$0x1234eb01`, 1 to
`$0x1085b437`, never twice), then the compendium entry and unlock state 15 as for any added kit. The award ids come from
the game's award catalogue (`engine/weaponawards.py`, made by `tools/gen_weaponawards.py`). A weapon both characters
have is skipped; a kit asked for by id whose gun a character lacks refuses with `not_offered`, naming the gun. Copying
edits to another save (`/api/copy-edits`) keeps the ones `ready` there and names the rest in `skipped`.

`"addWorking": true, "addedTo": "trunk"` (1.53.0): an added gun (a weapons-list row the character didn't have) is written
stored, as the game writes a gun you buy, and the game keeps stored guns in the car's trunk: in a PS5 test an added Duke
1922 was in the trunk and Jason took it and carried it. The weapon wheel holds only carried weapons; added grenades and
sticky bombs are written carried and show there. The page keeps gun adds behind an Experimental switch (the More guns
list isn't confirmed: a Kozlov KVGA-12 added for Lucia wasn't found in her trunk).

Each character also has `finishOnly` (1.53.0): guns it holds that the gun shop sells with a standard kit but that hold
only other kits, the way the More guns list added the Kozlov KVGA-12, Hillinger Heathen, Girardi ES18, Scorpio Akulus,
Goodwin Comshot 12, Fairview FF-50 and Shrewsbury SMS-01 before 1.53.0 (one finish, no parts), a shape no game-written save
shows. An entry is `{"id": "62315124", "label": "Kozlov KVGA-12",
"kind": "", "name": "weaponspec_shotgun_auto_default", "finish": "79e5735b"}` (`finish`: the finish the old recipe wrote,
when the gun holds it). Nothing changes such a gun; the page says it may not work and to look in the car's trunk first. These seven are now added with the
shop's standard kit and its parts from the game's item database (`engine/gamekits.py`), and "Every finish" puts the old
finish beside it, not equipped.

Every guns edit, and every save edit as a whole (`/api/patch`, except one with Save data `raw` values), is checked
afterwards against what the characters held before: every weapon row, kit, part and camo under the weapon container must
still be there, as the same row under the same parent (for the guns edit also in the same slot, quantity and equipped
state). Otherwise nothing is written and the edit is refused with `weapons_lost`, naming the weapon.

`consumables` lists each character's consumables (`null`, with the reason in `errors.consumables`, when the save can't
show them): `characters`, one per character (`key`, `name`), with `problem` (a refusal code, below, while nothing can
be changed), `items` and `itemsFree` (the inventory's Items entries, and those left under 5,328), and `consumables`,
always the same four in the same order:
`{"id": "11b52f05", "key": "adrenaline", "name": "consumable_pocket_bullshark_001", "label": "Adrenaline", "value": 1,
"max": 3, "state": "raise"}`. `value` is how many the character carries (0 without one), `max` the most a character
carries, and `state` what Max does: `add` (it has none: a row is added), `raise` (fewer than `max`), `full` (at `max`)
or `over` (above it, which no game-written save holds: left as it is).

`missingAmmo` lists the ordinary ammo types each character doesn't carry yet (`null`, with the reason in
`errors.missingAmmo`, when the save can't show them): `characters`, one per character (`key`, `name`), with `problem`
(a refusal code, below, while nothing can be added), `items` and `itemsFree` (the inventory's Items entries, and those
left under 5,328), and `missing`, each entry
`{"id": "0fbfda6f", "type": "sporting", "name": "ammo_sporting", "label": "Small game rifle ammo", "full": 200}`.
Only the ten ordinary ammo types with known full loads are offered (`pistol`, `revolver`, `smg`, `rifle`, `shotgun`,
`sniper`, `marksman`, `mg`, `minigun`, `sporting`). Experimental, not tested on a PS5 yet.

## GET /api/garments

Notes on garments, as data (engine/garments.py, read only, the same for every save): every garment the app knows, the bundled
saved outfits with their garments, the StateName words and the categories. Nothing here is used to decide what an edit
writes. No picture, model or link to another site is bundled (from 1.51.0 a garment's 3D model comes from Save
Garage's own models, `GET /api/models3d`). The Wardrobe shows the notes.

```jsonc
{
  "garments": [{"id": "5d61ba5b", "label": "Fishnet stockings", "name": "garment_s01_basebottomstights_fr1_002_001",
                "nameFrom": "search", "grade": "confirmed", "type": "basebottomstights", "body": "fr1", "model": "002",
                "colour": "001", "cat": "underwear", "kind": "clothing", "who": ["lucia"], "slot": "75eb6957",
                "tags": ["edited"], "inCatalogue": true, "note": "…"}, …],
  "outfits": [{"id": "j-880274e1", "who": "jason", "name": "Jumpsuit", "slot": "880274e1",
               "kits": [["fe635241", "44e21c90"], …]}, …],
  "states": {"44e21c90": "base", "026594cd": "down", …},
  "slots": {"75eb6957": "slotid_wardrobe_undergarments_lower", …},
  "categories": ["tops", …, "piercings", "costume"]
}
```

`nameFrom`: `catalogue` (the item catalogue's name), `outfits` (outfitdata.NAMES) or `search` (engine/garmentdata.py,
found by hashing the naming pattern over every real model). `grade`: `family` or `single` for a search name (another
colour of the same model named too, or not), or from the hand-checked notes `confirmed` (two independent proofs),
`ps5` (seen on a PS5) or `candidate` (a likely reading, not proven); a costume piece nobody has a
reading for has no `grade` and the label "Costume piece". `model` and `colour` are the two
numbers of the name; `who` the characters that can have it (the catalogue's, else the bundled outfits', else the name's
body code). `outfits` lists the bundled outfits that hold the garment and `states` the StateNames they use.
`hidesOutfit` lists the
characters for whom a PS5 showed the garment hiding a whole saved outfit (`equip.HIDES`); the Outfit editor and Equip
item by hash refuse it for them (`hides_outfit`).

## GET /api/garment-names?lang=de

The wardrobe's garment names in one of the page's languages (engine/garmentnames_i18n.py, read only, the same for every
save), for display and search only: nothing that checks or writes a save reads them. From 1.52.0. `lang` is one of the
page's language codes (`de`, `nl`, `fr`, `es`, `pt-BR`, `it`, `pl`, `ru`, `ar`, `ja`, `ko`, `zh-CN`); English, or a
code it doesn't know, answers empty maps.

```jsonc
{"lang": "de", "gameText": true,
 "names": {"5d61ba5b": "Netzstrumpfhose (Schwarz)", "fffc9516": "SWAT-Hose (wahrscheinlich)", …},
 "types": {"bootshiking": "Wanderstiefel", …}}
```

`names` is per item hash the game's own name in that language (its text tables, "Name (Variant)" as in English), or,
for a piece the game has no text for, Save Garage's own descriptive name translated. `types` translates
`itemcatalog.TYPES`, the words for pieces with no other name. `gameText` is false for Dutch and Arabic, which the game
doesn't ship: the page keeps the game's English names there, as the game shows them to those players.

## GET /api/outfit-art

Outfit screenshots the user supplies, on this computer only: `{"items": {"<stem>": "<url>", …}}`, from
`ui/art/outfits/` (served as `art/outfits/<file>`) and the data folder's `outfit-art/` (served as
`/api/outfit-art/<file>`, which wins for the same stem). A file counts when its name is a letter or digit, then up to 95
letters, digits, `.`, `_`, `-` or spaces, and ends in .webp, .png, .jpg or .jpeg, and it holds 1 byte to 16 MB. The
stem is an outfit's id (`l-9c0b9d3b`), `<who>-<slug of its name>` or `<who>-slot-<n>`. `GET /api/outfit-art/<file>`
sends one of the data folder's files, only when its first bytes are the image its name says, with
`X-Content-Type-Options: nosniff`. Nothing is uploaded anywhere.

`POST /api/outfit-art?key=<stem>` (the stem: a-z, 0-9 and `-`, up to 64) with an `application/octet-stream` body of
1 byte to 16 MB keeps a PNG, JPEG or WebP (checked by its first bytes, else `bad_image`) as `outfit-art/<stem>.<ext>`,
replacing one with another extension. `POST /api/outfit-art/remove` with `{"key": "<stem>"}` deletes it. Both answer
the new list, and only this computer (a client SAVEGARAGE_ALLOW lets in gets 403).

## GET /api/models3d

Every 3D view (`engine/models3d.py`, the page's `ui/viewer3d.js`, `ui/garage3d.js`). Static, no save needed, nothing
written, nothing fetched by the engine. One source: Save Garage's own 3D models (1.51.0 removed GTA VI Explorer, its
proxy `GET /api/models3d/file`, its setting and `POST /api/models3d/settings`):

```json
{"feature": "models3d",
 "assets": {"base": "https://savegarage.dev/assets3d/", "default": "https://savegarage.dev/assets3d/"},
 "source": "..."}
```

- `assets.base`: where the models are: `https://savegarage.dev/assets3d/` (`default`) unless config.json
  `"models3d": {"assetsBase": "https://.../"}` names another address (testing only: an `https://` folder, or
  `http://127.0.0.1:<port>/` and `http://localhost:<port>/`), or `""` (3D off). There is no setting in the page. The
  page reads `<base>manifest.json` itself. Without an engine (the savegarage.dev demo) the page tries `/assets3d/` on
  its own site.

  From 1.51.0 the manifest is the web3d export's, `"format": "save-garage-web3d/1"`:

```json
{"format": "save-garage-web3d/1",
 "characters": {"lucia": {"base": {"file": "characters/lucia/base.glb", "bytes": 664712, "body_shape": "63c708e9",
                                   "mesh_layers": {"<drawable GUID>": "<layer hash>"}},
                          "hair": {"file": "characters/lucia/base_hair.glb", "bytes": 464696},
                          "poses": {"named_heavy": {"file": "characters/lucia/poses/named_heavy.json", "bytes": 9000}}}},
 "garments": [{"item_id": "0db60faf", "character": "lucia", "slot": "top", "layer": "15793985",
               "hides": [["<layer hash>", "<64 hex digits>"]], "preset_rgb": [245, 240, 215], "strand_hair": false,
               "file": "wardrobe/lucia/0db60faf_9dd9261fe427abf9.glb", "bytes": 91140,
               "hd": {"file": "hd/wardrobe/lucia/0db60faf_9dd9261fe427abf9.glb", "bytes": 300000}}],
 "garments_by_item": {"lucia:0db60faf": [0]},
 "looks": {"lucia": [{"outfit_id": "fe59f3f4", "hd": {"file": "hd/looks/lucia/217.glb", "bytes": 2500000,
                                                       "hair": {"file": "hd/looks/lucia/217_hair.glb"}}}]}}
```

  `<base>thumbs/manifest.json` (`{"format": "save-garage-thumbs/1", "size": 256, "items": {"lucia": [item ids], …}}`)
  lists the garments with a picture at `<base>thumbs/<character>/<item id>.webp`, rendered offline from the models by
  `tools/thumbs3d/render.mjs` for the 3D editor's catalogue cards (the page's `img-src` allows the assets origin).

  The 3D outfit view (Outfit editor, Saved outfits) loads the character's base, binds each worn garment to its bones by
  name (a bone is shared only when its rest pose and parent match; the others are grafted under their parent), hides
  the triangles other worn pieces cover (`COLOR_1` regions against the `hides` masks of the mesh's layer), and adds the
  base hair unless strand hair is worn. The 3D editor (an outfit slot in the Outfit editor) lists the manifest's
  garments per `slot` and drawable, each item id a colour (its `preset_rgb` the swatch); a pick is an Outfit editor
  draft change like any other (same Check, refusals and Undo). A body shape is a pose: per bone glTF TRS over the base's rest pose. Saved
  outfits built from the game's own outfit (`gameOutfit`) show that whole look instead, on High. Quality (1.54.0,
  `ui/quality3d.js`, one setting for every 3D view, kept in the browser): `hd` files on High, which is never picked for
  the player and never loads by itself; the web tier on Normal (the default) and on Simple (no game room behind the
  model, smaller pictures, no smoothing: the default on a phone, a small screen, a slow connection, 4 GB of memory or
  less or a software graphics driver, and after a 3D load the page didn't come back from or a lost WebGL context). Colours are baked into the files; `preset_rgb` is applied only
  to a garment marked `"colours_baked": false`. Files use EXT_meshopt_compression, which the page decodes with
  meshoptimizer's plain-JavaScript decoder (no WASM, no worker). The earlier flat layout below is still read:

```json
{"version": 1,
 "bases": {"lucia": {"file": "bases/lucia.glb", "size": 6400000}, "jason": {"file": "...", "size": 0}},
 "garments": {"<item hash>": {"file": "garments/<name>.glb", "size": 590000, "slot": "torso", "tint": "#2a6fd6"}},
 "vehicles": {"<model hash>": {"file": "vehicles/<name>.glb", "size": 8400000, "paint": ["<material name part>"],
                               "configs": {"<label>": {"file": "...", "size": 0}}}}}
```

  `file` is a path under the base (no `..`, ending in `.glb`); `tint` is `#rrggbb` or `[r, g, b]`. A base is a skinned
  body: the page binds a skinned garment to its bones by name. `paint` lists parts of the material names that are the
  paint. The host must allow the page's origin (CORS): savegarage.dev sends `Access-Control-Allow-Origin: *` for
  /assets3d/. `tools/serve_assets3d.py <folder>` serves a local copy on 127.0.0.1 for testing.

  Since 1.51.0 the page also reads the web3d export's format, `"format": "save-garage-web3d/1"` (`ui/garage3d.js`
  readGarage, the Garage's 3D editor and View in 3D): `vehicles` keyed by model hash, each a `body` (files always shown),
  `pieces` (`{key: {file, bytes, role}}`: wheels, brakes, switchable parts) and `configurations` (the game's, by number:
  `pieces`, `body_hidden` nodes, `colour_rgb`, `paint_linear`, `emergency`), and `palettes` (the game's colour lists).
  Materials named `*#paint` are the body paint. A high-detail tier, when the export adds one, is read from a vehicle's
  `hd` (or `tiers.hd`) as another `body` and `pieces` with the same keys; a piece it lacks comes from the web tier. These
  files are meshopt-compressed (`EXT_meshopt_compression`): the page decodes them with meshoptimizer's decoder
  (`ui/vendor/meshoptimizer`, the plain-JavaScript reference decoder: no WebAssembly), and only these.

  Since 1.51.0 the Teleport tab's 3D map also reads `<base>map/manifest.json`, when there is one: the game's distant
  city models, in 1024 m tiles, which it loads near the camera in place of its own building boxes (without them, or
  offline, the map is complete on its own; nothing else changes):

```json
{"format": "savegarage-map/1", "kind": "teleport-map-tiles", "tileSize": 1024,
 "axes": "glTF y-up: x = world x, y = height, z = -world y",
 "tiles": [{"id": "c_slod4_-1_0", "file": "slod4/c_slod4_-1_0.glb", "box": [-1024, 0, 0, 1024], "bytes": 206288,
            "triangles": 7470, "sha256": "..."}]}
```

  `file` is a path under `<base>map/` (one folder, a name ending in `.glb`); `box` is `[x_min, y_min, x_max, y_max]` in
  world metres. Each tile is checked as any model is (self-contained glTF 2.0, no decoder needed) and drawn as it is,
  already in world space. The tiles Save Garage hosts are GTA VI Explorer's world3d `slod4` models (six.mics.dev, by
  Mic Scripts), repacked with their pictures inside each file: 215 tiles, about 25 MB.

### The page's Content-Security-Policy

`index.html` is sent with `default-src 'self'; script-src 'self' '<hash of its import map>'; style-src 'self'
'unsafe-inline'; img-src 'self' data: blob: [the assets origin]; font-src 'self'; connect-src 'self' blob: [the Save
Garage assets origin, while set]; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'`. `blob:` is how the viewer
reads a model's own pictures (the 3D viewer reads them as `<img>` from `blob:`). No eval and no WebAssembly: the meshopt
decoder is plain JavaScript.

## GET /api/items/catalog

Every item the Wardrobe and gear section can add (engine/itemcatalog.py, generated by dev_scratch/gen_itemcatalog.py from
the research catalogue of the owner's game-written saves, the "100%" save and the mega save; thanks to slaysohard on
Discord for the mega save). It holds names, the game's text, hashes and slots only: no GUIDs, account fields or console
values. The same for every save, so the page reads it once.

```jsonc
{
  "tags": {"game": "seen in a game-written save", "edited": "only seen in edited saves: the game may drop it",
           "edition": "edition or bonus item", "story": "story item: adding it before its mission may clash"},
  "types": {"tshirtcrewneck": "T-shirt crew neck", …},     // garment types, for names like garment_s01_tshirtcrewneck_fr1_004_027
  "guns": {"298d4e30": {"kit": "ca5732be", "ks": "57d30765", "keq": 1, "p": [["39c3a142", "8b1087b1"], …], "src": "game"}, …},
  "items": [{"id": "324ecb8c", "k": "clothing", "l": 4, "c": "L", "s": "106d71ba", "cat": "tops", "tg": ["edited"],
             "n": "garment_s01_sweatshirtcrewneck_fr1_004_027"}, …],
  "itemLimit": 4095, "itemMax": 5328
}
```

Each item: `id` (8 hex digits), `k` its kind (`clothing`, `piercing`, `nail_polish`, `makeup`, `toenail_polish`, `grillz`,
`hair`, `tattoo`, `phone_case`, `phone_tint`, `phone_wallpaper`, `phone_ringtone`, `weapon`, `weapon_kit`, `attachment`,
`camo`, `finish`), `l` the list it goes in (1 main, 3 weapons, 4 wardrobe), `c` who may get it (`L`, `J` or `LJ`: female
garments to Lucia only, male ones to Jason only, appearance items as the saves show them, gear to either), `s` its slot,
`cat` the page's category, `tg` its tags (`game` or `edited` first, then `edition` and `story` where they apply), `n` the
item's name and `t` the game's text where known. Gear has `g`, the guns it fits (and `gs`, its slot on a gun where that
differs from `s`); a gun's standard kit, the kit that carries the parts, has `b: 1`. `guns` is each weapon's recipe, the
rows a new gun gets: `kit` and `ks` (its slot) and `keq` (whether it is equipped), `p` the factory parts under the kit
(fitted), `u: 1` and `ammo` (`[item, amount]`) for a thrown weapon, which goes at the unowned slot with the ammo row it
comes with, and `src`: `gundata` (the guns the Ammo tab adds), `game` (from game-written rows) or `editor` (from rows
another editor wrote).

Left out of the catalogue: tools and fists (fishing rod, flashlight, metal detector, binoculars, camera, the sports
balls), weapons only ever seen stored elsewhere (no recipe: baseball bat, machete, flare gun, gas can, one claw hammer),
armour vests (they stack in the locker), the entries every save already has (the body, the phone, the saved-outfit
slots), and seven pieces of gear that only fit those weapons.

## GET /api/items?file=…

What each character of this save has of the catalogue, for the Wardrobe and gear section:

```jsonc
{
  "characters": [{"key": "lucia", "name": "Lucia", "problem": null, "items": 247, "parents": 66,
                  "rows": {"1": 160, "3": 8, "4": 17}, "have": ["324ecb8c", …],
                  "guns": {"298d4e30": {"base": true, "kitInUse": true, "kits": ["ca5732be"], "parts": ["0c05c5c7", …]}},
                  "ammoOnly": [], "containers": {"wardrobe": true, "phone": true},
                  "indexDigits": {"wardrobe": 1, "phone": 2, "container": 1, "root": 1}}, …],
  "guidDigits": 20, "itemLimit": 4095, "itemMax": 5328, "size": 1303232, "sizeLimit": 2080000 | null, "risk": "experimental"
}
```

`have` lists the catalogue's wardrobe, appearance, phone and weapon items the character has anywhere in its inventory;
`guns` its guns (any weapons-list row), each with whether it has its standard kit (`base`), whether a kit is in use, the
catalogue's kits it has and the parts under its standard kit. `ammoOnly` names thrown weapons whose ammo it has without
the weapon (left alone, as on the Ammo tab). `problem` is a refusal code (below) while nothing can be added. `items`,
`parents`, `rows`, `guidDigits` and `indexDigits` let the page work out the inventory slots and bytes a pick adds.

`variantStates` (`engine/weaponunlocks.py`) says how many weapon variants the characters own that the weapon locker won't
equip yet, because their state in the save's unlock lists isn't the owned one (15): `{"count": 2, "ids": ["520e3438",
…], "owned": 18, "unlisted": 0, "garments": 138, "problem": null}` (`unlisted`: owned variants in neither list, left
alone; `garments`: owned garments listed at state 0, which the wardrobe doesn't show; `problem`: `unlock_layout` when
the lists can't be read). The page offers the `fixVariants` edit when `count` isn't 0; it raises those garments to 15
too.

It also carries `outfits`, the saved outfits each character can be given ([Saved outfits](#saved-outfits-wardrobe-and-gear-experimental)),
or `null` with the reason in `errors.outfits` when this save can't show them:

```jsonc
"outfits": {
  "characters": [{"key": "lucia", "name": "Lucia", "problem": null, "itemsProblem": null, "items": 1069, "itemsFree": 3353,
                  "free": 10, "inUse": 1,
                  "outfits": [{"id": "l-563e915a", "name": "Dirt Bike", "number": 1, "label": "c0d82033", "slot": "563e915a",
                               "src": "both", "state": "add",
                               "garments": [{"id": "dbde4a3f", "state": "9c783318", "catalog": false, "owned": false, "n": null}, …]}, …]}, …],
  "types": {"backpacktank": "Backpack tank", …}, "slots": 11, "itemLimit": 4095, "itemMax": 5328, "risk": "experimental"
},
"errors": {}
```

Per outfit: `name` is the game's text for its label (`null` without one: the page calls it Outfit and its `number`),
`src` where it comes from (`both` third-party saves, or the `mega` save only), and `state` what an edit would do: `add`
(its slot is empty), `has` (the slot holds this very outfit) or `slot_in_use` (the slot holds another outfit, such as
the player's own: left alone); `null` while `problem` names a layout the edit refuses (`outfits_layout`). Per garment:
`catalog` (clothing the Wardrobe can add to this character), `owned` (in its inventory; `null` while `itemsProblem` says
the inventory can't be read, and then no garment can be added) and `n` (a name a hash search found, for garments the
catalogue doesn't name; `types` gives the words for their types). `free` and `inUse` count the character's 11 outfit
slots. `leftovers` counts the ones holding a name but no garments, which the game emptied itself and doesn't list: they
count as empty (each `outfitSlots` entry has `leftover`), so an add may write over one (1.50.0, not tested on a PS5 yet).
A name with no garments that is the game's "Outfit" (`cbe62f7c`) is a naked outfit the player saved and stays in use.

## GET /api/wardrobe-check

Whether the clothes an earlier clothing edit gave Lucia or Jason are in the saves of the open PS5 download
(`engine/wardrobecheck.py`, 1.52.0). The newest earlier download of the same PS5 account whose saved edit gave at least
5 catalogue garments is checked (what the edited copy owns and the original didn't); each save of the open download, as
the PS5 sent it, holds them when each character owns at least 90 % of them. Nothing is changed. `{"status": null |
"present" | "elsewhere" | "missing", "file": the save that was edited, "download": its download ("YYYYMMDD-HHMMSS"),
"garments": how many it gave, "holding": [saves of this download that hold them]}`. The Edit step warns on `missing` (no
save has them: the send-back didn't land, a cloud copy or another save replaced it, or it was never sent) and
`elsewhere` (another slot has them). `404 {"error": "no_slot"}` without a PS5 download.

## GET /api/cloud-check

Check my saves for cloud problems (engine/cloudcheck.py, 1.51.0): what an older send-back left in the saves of the
open download that a PS Plus cloud copy fails on (CE-100028-1). Nothing is changed. `{"slots": [...], "flagged",
"fixable", "totalBytes", "fullSetBytes"}`; each slot has `file`, `kind` (`manual` or `autosave`), `imageBytes` (the
downloaded image), `normalBytes` (the game's own: 8 MiB, the Autosave 20 MiB), `declaredBytes` (what its param.sfo
declares), `allocation` (`ok`, `repair`, `mismatch` or `unchecked`, as encsave.check_allocation), `saveFileBytes` and
`packedBytes` (the save file's length and about what the 1.49.0 room gives it), `repacked` (already edited or
re-packed in this session, so not checked again), `problems` and `unfixable` (codes: `unpacked`, stored uncompressed as
a send-back before 1.49.0 could leave it; `room`, a save file more than twice what it needs; `allocation_repair`, the
known mismatch 1.50.0 repairs; `allocation_mismatch`, any other, which a re-pack can't fix; `oversized`, an image bigger
than the game's own), `flagged` and `fixable` (every problem fixable by `POST /api/cloud-fix`). `totalBytes` is the
size of everything the PS5 gets back; `fullSetBytes` the Autosave and 15 manual saves at their usual size (140 MiB).
`{"error": "no_slot"}` (404) without a download from a PS5.

## GET /api/garage?file=…

What the Garage section shows and offers for this save: `garage.read()` (see [Garage](#garage-vehicles-and-properties)
below) with the save's `sizeLimit` (the Autosave's 2,080,000 bytes, `null` for a manual save). Read once per save. It
is about 120 KB, most of it the model catalogue and the 39 properties, which are the same for every save apart from
`owned`. Each of the save's `vehicles` also has `key` (its record id, `null` without a record), `plate` (the plate
its record holds, for every car whose record can be read since 1.51.0, its 8 positions with the blanks at the end left
off, such as `EN4  76T` or `AB   C`; `null` for the placeholder or no record), `plateState` (`set`, `placeholder` for
the game's `BOB  RU`, or `none` without a readable record), `plateEdit` (whether `plates` below can change it),
`plateTested` (`false` where a change isn't tested on a PS5 yet: a placeholder or a street-form record), `plateWord`
(the record's `plate_text` part word as 8 hex, or `null`: the game shows that word's fixed plate and writes it back over
the plate bytes, so it is removed whenever Save Garage writes a plate; see below) and `plateWhy`
(`no_record`, `not_parked`, `shared` or `layout` when it can't be changed; `street_record` or `no_plate` for the two
untested kinds that can). `plates` says how a plate is laid out: `length` 8,
`half` 3, `gap` 2 (the positions under the state emblem), `chars` (A-Z and 0-9) and `donor` (`SAV  GAR`).
Each vehicle also has `appName` (its name in the phone's vehicle app, Scooter Bros: the two words of `NameOptions1`
and `NameOptions2` joined, such as `Dream Car`, or `null`), `nameWords` (those two columns as 8 hex, `00000000` for no
word), `shareable` and `shareWhy` (whether it can be shared as a vehicle code, and the code why not:
`share_not_parked`, `read_only`, `vehicle_active`, `share_no_record`, `model_held_back`, `share_edition_car`; see
[vehicle-share.md](vehicle-share.md)). `appNames` lists the app's 119 name words in the game's order (`{hash, text,
list}`, `list` `first` or `last`) and `share` says the feature is `experimental` and `tested` (two cars on one PS5;
[vehicle-share.md](vehicle-share.md), "PS5 test").

## GET /api/stats?file=…

Every stat in the save as compact columns per typed group (`base`, `qual`, `owner`, `value`), the readable names
that are known, the rows that change between the downloaded saves (`varies`) and the protected rows: the money stats
the Money tab keeps in step (`protected`, their base indexes, found by name as the money edits find them).

## GET /api/completion?file=…

Everything the Completion tab shows, one key per part: `stunts`, `compendium`, `discovery`, `challenges`, `gyms`,
`activities`, `checklist` (the game's 100% checklist: `lines` with `key`, `label`, `section`, `value`, `of`, `percent`,
`weight`, `grade`, `module`, `done`, plus `overall`), `tasks`, `gangs`, `robberies`, `fencing`, `activities2`, `hoops`,
`vehicles`, `collectibles`, `cheats`, `missedEvents`, `storyFixes`, `hideoutWatches`, `heistPrep` and, on a PS5 save,
`sidemissions`. A part a save can't show yet (an early save lacks some records) is `null`, and
`errors` says why, so the other parts still work.

Each checklist line also says whether the item data behind it agrees with it, so a line set on its own (by a
third-party editor, the stats editor or a counter-only edit) doesn't pass for a played one: `itemsAgree` is `true`
when the records, map flags, per-item rows or lists the line's module reads support its counter or percentage,
`false` when they contradict it, and `null` when no reader can tell (card sets, WAiNK, flamingos and playlists, or a
part the save can't show). `itemsSource` names the part that was read (`tasks`, `robberies`, `activities2`, …) and
`itemsDetail` holds the numbers compared, for example `{"counter": 397, "completed": 34}` for stunts or
`{"counter": 22, "typesMin": 2, "typesMax": 2, "locationsConsistent": true}` for bank jobs. `checklist.items` sums
them up: `{"agree": 15, "disagree": ["gangs", "bankjobs", …], "unknown": ["cardsets", …]}`. The checks hold in every
game-written save; the optional tasks counter may lag behind its records (the game recounts it when a task completes)
but not lead them. `/api/preview` leaves them out.

`stunts.groups[]` also has `doneExtra`: how many of the type are at `completionstate` 3. For stunt jumps that means
done with their challenge, for base jumps under par time. Bridge and knife flights have none.

In `activities2`, the shooting-range and race-challenge lines read the game's medal scale, `highestmedal` 0 none,
1 passed, 2 bronze, 3 silver, 4 gold: each item has `medal` (the stored value), `medalName` and `gold`, and the line
has `medals` (items per medal name, e.g. `{"gold": 42}`) and `belowGold` (items `full` would still raise to gold).
Versions 1.36 and earlier wrote 3 as gold; those items now read as silver, `consistent` is `false` while the counter
still counts them, and `full` raises them to 4 and the counters to their recount, without counting them twice. Each
line's `confidence` is `verified`, `inferred`, `experimental` or `counter_only`; shooting ranges are `verified` (the
values a genuinely completed save holds; scores aren't written) and race challenges stay `inferred`. Races and drones
are `experimental` (1.49.0, not tested on a PS5 yet): the page picks `full` for them, as for `verified` lines, and `full`
needs `unverified_ok`. On races, `full` also writes the game's own race results in ContentPools for the races whose
ContentIds are known (the Hit 'n' Run VC pool, three Mud Club races, the Animal Crackers pool and four Gellhorn Raceway
races, with the VC best-finish ints), at the end of each
pool's list, skipping a pool the game hasn't created, and checks them after writing; the races line has `records` (per
pool: `pool`, `label`, `present`, `known`, `won`, `contents`) and the log a `race_records` entry (`added` per pool,
`ints`, `skipped`). On drones, `full` marks every route flown under par (`completionstate` 3, an attempt) and every
venue found, and writes each route's own result (finished and passed_bronze for 42 ContentIds in the droneracing pool),
as a save with all 42 routes flown by hand holds them (1.51.0; 1.49.0 and 1.50.0 wrote `completionstate` 1 and no
records, which left the routes not done in the venue list; the new write is not tested on a PS5 yet); the drones line
has `records` too and the log's `race_records` entry `"drones": "untested"`; best times aren't written. The counters of both lines are raised
to their recount and never lowered, so `full` after an earlier `counter` pick doesn't count anything twice. Each shooting-range item also has `id`
(`<range>/<tier>`, such as `rodgersalienrange/master`) and `rangeLabel` (its range's name in the game text). The
Completion choice `{"activities2": {"lines": ["shootingranges"], "level": "full", "courses": [ids]}}` writes only those
courses (GitHub issue #37): each gets gold, its unlock and one completion, every other course keeps its values, and the
medal and unlock counters are recounted from all 42 courses and never lowered. `courses` with another level, without
the shooting ranges among the lines, or naming a course that isn't one of the 42 is `bad_request`.

In `activities2`, the lines `videogames`, `races`, `racechallenges` and `drones` also have `unlocks` (`done`, `of`,
`locked`, `unlisted`): their entries in the game's unlock lists (`unlock_arcade_<game>_unlocked`,
`unlock_racing_<series>`, `unlock_race_challenge_<name>`, `unlock_story000_drone_racing_payment_<venue>_paid`), where 2
means unlocked or paid, as the game writes it. `full` on one of these lines raises its entries to it, so a video game
Save Garage marks played is no longer locked in the game's menu. Entries the story may set are never written: the flow
entries (`unlock_flow_story000_*`), `unlock_racing_ambrosia` / `_others` and the race challenges `hamlet_bmx_stunt_run` /
`waning_sands_challenge`. `extras` lists the optional parts a Completion choice can name in `extras`; today only
`unlocks` (all 32 entries, whatever lines are picked), with `key`, `label`, `line`, `confidence`, `done`, `of`,
`locked`, `unlisted` and `problem`. Example: `{"activities2": {"lines": [], "extras": ["unlocks"]}}`. With `extras` and
no `lines`, no line is written; without `extras`, a missing `lines` still means all; an unknown extra is `bad_request`.
The log has one `unlocks` entry (`ids`, old and new `states`, `unlisted`).

In `robberies`, each of the `lines` is checked against the counters it is the sum of: `typesMin` and `typesMax` (the
same number, except for STICK UPS, which counts convenience stores, liquor stores and fast food joints (Hank's Waffles
from the story's montage among them) and maybe types the game-written saves never show, so it is a range),
`typesConsistent` (the line within them), `locationsConsistent` (those counters equal the locations flagged on the map)
and `itemsAgree` (both; `null` where neither can be told). A line set on its own, as third-party edits do, reads
`false`. `itemsAgree` at the top is all the lines together. `vaultBanks` lists the five banks whose vault the game
itself marked in a save (Fleeca - Tequesta, a small bank, among them) and `likelyVaults` the 13 the default marks.
`locations` now also holds two gun shops, two delis and a kiosk (`writable` false: read only); the convenience stores'
row of `types` counts fully hit kiosks (`kiosks`, `kiosksFullyHit`), as the game does, though a kiosk isn't one of the
line's 72 stores. The fast food joints' row has `montage` (Hank's Waffles, counted by the story without a map entry) and
`montageRobberies`, and is consistent when its counter is its flagged joints or one more. The liquor stores' row has
`dutchCourageOnConvenience`: Dutch Courage, the 14th liquor store, is fully hit but counted on the convenience stores,
as 1.45.0 and earlier marked it. The rows of the banks and payday loan stores also have `registersTaken` /
`registersCounter` and `safesTaken` / `safesCounter` (the flagged 0x200 / 0x400 bits against `robbedtillsunique` /
`robbedsafesunique`), `registersConsistent`, and `fullWithoutRegisters`: locations fully hit without registers and safe,
as 1.45.0 and earlier wrote them.

In `collectibles`, the `kenton` category reads the line's counter, `numcollected.collectiblesetscompleted` (`counter`,
`counterRow`, and `counterMatches`: whether the KENTON percentage is what that counter gives), the 30 `treasures`
(`found`, and `returned`: those the game marked returned to Kenton) and the N.S. del Ocio doubloons, and `soldDollars`
(what Kenton paid). It stays read only: asking for it is refused with `not_offered`. The checklist's KENTON line now
has this counter too. The `cards` category adds `turnedIn` and `turnedInSum` (cards the player turned in, the table's
fifth column, `turnedInCounts`), `setsTurnedIn` and `soldDollars`; `tables.turnedIn` counts turned-in entries in the
whole table. Turned-in entries are never changed, and the column is never written.

The `flamingos` category also exposes read-only `items`, one for each of the 125 known keys: `suffix`, `name`,
`hash` (eight lowercase hexadecimal digits), `state`, and `records` (every matching table row, with zero-based
`index`, `timestamp` and `flags`). `state` is `recorded_found` for flags 5 or 7, `zero` only for timestamp 0 and flag 0,
`unknown` for any other pair, `missing` when the key is absent, or `duplicate` when it occurs more than once. Missing,
unknown and duplicate records must not be presented as remaining flamingos. The existing category counters retain
their earlier behaviour, including reading only the first row of a duplicated key.
These are save records, not confirmed world states: the flamingo format is experimental, an edited save can contain
flags without a played pickup, and a zero record is only a candidate for an undestroyed flamingo. The names and hashes
have no map coordinates or established correspondence to the numbering in external guides. Inspecting or filtering
these records does not select an edit, change a save or prepare a send-back.

In `discovery`, six categories have a name and the kind `collectible`: the hoops of each county,
`basketball_<county>county` (`7cb6fc16` Vice-Dale 49, `3b81b871` Mariana 18, `007b0d05` Kelly 14, `d6327067` Leonard 14,
`08957af2` Lummox 5), and Ahol street art, `streetartahol` (`570bff9c`, 112). They are shown like stunt and gang
categories and not edited from there: naming one is refused with `blocked_collectible`, and `"all"` leaves them out.
The `hoops` and `collectibles` choices complete them once all their items are done. Kelly, Leonard and Lummox are the
name pattern's guess (no save has shown them), so they are only completed once the game has made their record in the
save. `a452f0bf` (122) has a label (probably WAiNK scans and underwater discoveries, not confirmed) and stays `unknown`.
In `hoops`, `map` has one entry per county label: `category` (the hash), `state` (`complete`, `partial` or
`not_started`), `bits` (`[set, of]` while partial, else `null`) and `confirmed` (`false` for Kelly, Leonard and Lummox
until the game has made their record); `mapToComplete` counts the counties whose hoops are all scored and whose
category can be completed. In `collectibles`, the experimental `extras` category also has `ahol`, `goldDoubloons` and
`meteorites` (found) and `aholMap` (`complete`, `not_started` or `[set, of]`); `other.infinite303.what` is
`"meteorites"`.

`compendium.counters.animals` and `.weapons` have `listedCounting` (listed entries known to count), `listed` and
`consistent` (the counter is between the two: a complete save counts a few entries no table names). The two animal
counters aren't always equal: a complete save has 255 and 232, and 232 (`animals.tabs`) is the total of the
compendium's tabs, so adding animals stops the second counter there. In `vehicles`, `pageSumConsistent` is gone: the
page counters' sum is studied.vehicles plus the tools only in older saves, so `pageSum` reports `pages`, `vehicles`,
`tools` and `excess`, and `pagesConsistent` says whether every page counter equals its listed vehicles. In `gangs`, a
location cleared in all three places with no successful hit counted is in step (`inSync`). In `fencing`, Tyrone is
among the jewelry `buyers`.

`cheats` is GTA VI's 62 story-mode cheats (`engine/cheatdata.py`: 61 from EizoVoid's GTA-VI-61-CheatCodes-Unlocker plus
Super Jump's `0x5469bc9c`).
`cheats.cheats` lists them in that order, each `{"name": "Drunk", "id": "1dbf68a3", "tracker": "731194da", "buttons":
["UP", "LEFT", "RIGHT", "UP", "UP", "LEFT", "RIGHT", "UP", "LEFT", "RIGHT"], "effect": "Instantly makes you and your
partner drunk.", "condition": "Spend $2,500 on alcohol.", "state": 0, "unlocked": false, "trackerDone": false}`: `id` is
the cheat's entry in the save's unlock lists and `tracker` its record in challenge set `d6d53427`; `buttons` the D-pad
sequence (in the game: up for the phone, then hold L1 + R1 and press it); `effect` and `condition` (how the game
unlocks it) the game's words; `state` the entry's state, `unlocked` whether bit 2 of it is set (the game sets it when it
unlocks the cheat), `trackerDone` whether the tracker is complete. `unlocked` counts the unlocked ones, and `storyFlag`
is the story unlock marker in the same lists, `{"id": "ca39875f", "state": 0, "set": false}` (state 0 before the story
ends, 15 after; `set` is bit 2, which lets the cheats be used before the ending). `problem` is a refusal code; then
`cheats` and `entries` are empty and `storyFlag` is `null`.

Kept, though the page now lists `cheats.cheats`: `done` of `of` trackers complete (62 records, one per cheat) and
`entries` in the order the tab lists them. Each entry is one pick:
`{"key": "0c7d4ae2", "kind": "single" | "pair" | "unmatched", "ids": ["0c7d4ae2"], "done": 0, "of": 1, "cheats":
[{"name": "Super Jump", "effect": "Increases the height of your jump by 10x with no fall damage.", "unlock": "Jump a
vehicle 15 meters or more over a drawbridge 50 times."}]}`. `effect` and `unlock` are the game's words; `name` is the
game's name for the cheat where its text has one that plainly matches, else `null`. A `pair` is a challenge category's
two trackers (5 challenges and all of them), which the save can't tell apart; `unmatched` is the 23 trackers that held
no progress in any save checked, with the 23 cheats they are between them.

## GET /api/completion/reapply?file=…

The checklist lines this save already reads as done where the page's pick for the line would still change the save,
for example a save completed by a version without the hoop map categories (#96), the activity menu unlocks (#97) or
the stunt county counters (#101): `{"lines": {"hoops": {"part": "hoops", "choice": {"hoops": "all", "scored": true,
"county_counters": "update"}, "changes": 2}, "stunts": {"part": "stunts", "choice": {"groups": ["jumps", "base",
"bridges"]}, "changes": 10}}}`. Each pick is run on its own through the part's apply, without writing anything, and a
line is listed only when that changes bytes (`engine/reapply.py`); `changes` is the number of log entries it wrote.
The 100% figure isn't part of the check. `stunts` is the stat edits of `POST /api/stunt-edits` for `groups` plus their
`stuntDiscovery`. The page shows these lines as "Done, can be updated" with an Apply again button.

## GET /api/world?file=…

The time of day (`clock`), `health` and `healthMax` (250, the game's overpowered maximum), and the armour of both
characters' outfits (`armour`, `armourMax`). Two more parts are read on their own; one a save can't show is `null`,
and `errors` says why:

- `player`: `characters`, one per character (`key` `lucia` or `jason`, `name`), with `meter` (attribute slot 24),
  `skills` (the values of slots 9, 10, 13, 14, 15, 19, 20 and 35), `profile` (the criminal profile score),
  `profileTier` (`professional` or `hardened` where a PS5 has shown the profile for that score, else null),
  `profileLevel` (the profile's level `$0x5a5b3473`, read only: what it counts isn't known),
  `attributesProblem` (a refusal code when the attributes can't be edited) and `vest`
  (`{"state": "worn" | "stored" | "can_add" | "no_vest" | "unknown", "armour", "max", "owned"}`: `worn` when the vest's
  wardrobe row is equipped and the vest is in the outfit the character has on, the two marks the game sets for a worn
  vest; `stored` when the vest is off and the game keeps its armour, which it shows only while the vest is worn;
  `can_add` and `no_vest` for a character with no armour, with or without the vest; `unknown` for anything else);
  `relationship` (`value`, `lowerCap` and `cap`, the range the story allows now, `level`, `locked`, `disabled` and
  `problem`, a refusal code while it can't be changed); and the limits: `meterFull` (100), `skillMin` and `skillMax`
  (1 and 99), `skillChoices` (60 and 99), `profileMin` and `profileMax` (-100 and 4), `profileNewGame` (-25),
  `profiles` (the picks offered: `{"key", "name", "value", "seen"}`, Professional at +4 and Hardened at -25, `seen` the
  scores a PS5 showed as that profile),
  `vestArmour` (150).
- `levels`: `characters`, one per character (`key`, `name` and `levels`: `muscle` (strength), `cardio` and `focus`, each
  `{"value", "stat", "max"}`, counted from 0 as the save keeps them: `value` is the level the game reads, `stat` the
  copy in the stats, `max` the highest Save Garage writes for that character (4 for Lucia's strength, 3 for Jason's and
  for cardio and focus), and `stuck`, true when either copy or the strength progress is past that; strength also has
  `progress`, its progress in quarter levels, and `progressConsistent`, whether that falls inside the level); `max`
  (the game's own tops), `charMax` (the tops per character), `repair` (the `levels` choice that takes every stuck
  level back to its top and repairs every body whose copies disagree, `{"body": n}`, or null), `weightMax` (3 from
  1.53.0), `weightOffered` (whether a `weight` choice is taken) and `problem` (a refusal code). Each character also has
  `weight` (null where the save doesn't hold it): `value` (the weight level, 0 to `weightMax`, brought into that range),
  `raw` (what the record holds), `stat`, `max`, `inShape` (the weight part of `$0x98a91935`), `consistent`, `bodyShape`
  and `outOfRange` (the record, its stat or `inShape` past `weightMax`); and, from 1.53.0, `body` (null where the save
  doesn't hold the weight): `value` (`$0x98a91935`, 4 x strength + weight), `level` (the record's strength), `weight`
  (the record's weight brought into range), `pick` (the strength the repair keeps: the record's, at most the top),
  `expected` (4 x `pick` + `weight`), `problems` (`above_top`, `body_value`, `weight_range`, `weight_copies`,
  `points`: each way the copies differ from a game-written save) and `needsRepair`.
- `growth`: `characters`, one per character (`key`, `name` and `capacities`: `healthmax`, `staminamax`,
  `meleestaminamax` and `specialabilitymax`, each `{"value", "label", "max", "consistent"}`); `max` (100) and
  `problem` (a refusal code). `consistent` says whether the save's four copies of that capacity agree.
- `fog`: the map's fog of war. `regions` uncovered in the save (`named` and `cells`), `known` (the regions Save Garage
  knows, now all 889: `knownNamed` 52, `knownCells` 837), `mapTotal` (889), `missing` (known regions the save still lacks),
  `unknown` (regions in the save that Save Garage doesn't know, kept as they are), `visited` and `visitedMissing` (the
  52 named regions' 'Region visited' stats that are true and false), `namedRegions` (each named region's `key`, `name`,
  `revealed`, `visited` and `keptCovered`, the map cells that would stay covered if it were left), `leaveDefault` (the
  region offered to leave for the game: of those that can be left, the one keeping the fewest cells covered) and
  `problem` (a refusal code).
- `radio` (experimental, engine/radio.py): `stations` (each `id`, `name` or null, `rows`, `locked`, `talk`: VCRR's talk
  episodes), `rows`, `lockedMusic`, `lockedTalk` and `problem` (a refusal code).
- `contacts` (experimental, engine/phonecontacts.py): `contacts` (rows in the phone's contact list), `onPhones`,
  `restore` (contacts the story took off the phones: `id`, `name`, `phones`), `add` (contacts this save has no row for)
  and `problem`.
- `teleport` (the Teleport tab, experimental, engine/teleport.py): `character` (`lucia` or `jason`, the character the
  save was made as, the only one whose position the save keeps), `position` (where the spawn script loads the player
  in) and `ped` (PlayerPed's copy), `apart` (metres between the two), `area` (a rough area name), `nearest` (the
  nearest spot of the list, with its `distance`), `spots` (the named places: `id`, `area`, `label`, `kind` `save` or
  `ground`, `x`, `y`, `z` as written, `high`), `bounds` (the ground grid's box for x and y, and the limits of a custom z),
  `lift` (1.5 m), `belowM`, `shoreZ`, `cell` (8 m) and `problem` (`teleport_no_player`, `teleport_character` or
  `layout_changed`). The edit is `{"world": {"teleport": …}}` with `{"marker": {"x", "y", "level"}}` (a point on the
  map, `level` `street` (the default), `lowest` or `upper`; its height from the ground grid as below), `{"spot": id}` or
  `{"custom": {"x", "y", "z"}}` (x and y on walkable ground, 1.5 m added to z, which may be at most `belowM` m under the
  lowest walkable surface there). Refusals: `teleport_water`, `teleport_no_ground`, `teleport_below_ground`,
  `out_of_range`, `bad_request`.

## GET /api/teleport/ground?x=…&y=…[&level=street|lowest|upper]

Where a marker on the Teleport tab's map puts the player (no save needed, nothing written), from the 8 m ground grid in
`ui/map/ground.bin.gz` (the page works it out from the same file): `x`, `y`, `level`, `street` (the walkable surface at
street level in the marker's 8 m square), `low` and `high` (a lower level and an upper surface, `null` where there is
none), `surface` (the level asked for, or street level when it has none, said in `same`), `z` (`surface` plus the 1.5 m
lift), `deck` (a motorway or a main road runs through the square, so its upper surface is probably that road on a bridge
or an overpass, which the game may move the player off), `confidence` (`ground`; `shore`: at most 1 m up within 16 m of
water; `lower`; `upper`; `deck`: `upper` where `deck` is true) and `problem` null.
Water (with no pier or bridge for `upper`), a square with no walkable surface, or a point outside the grid gives only
`problem`: `teleport_water`, `teleport_no_ground` or `out_of_range`. A missing or non-numeric `x` or `y`, or another
`level`, is refused with HTTP 400 `bad_request`.

## GET /api/savedata?file=…[&section=…&path=…&offset=…]

Without `section`: every section of the save (`hash`, `name` where known, `bytes`, `readOnly` reason, `risky`).
With `section` and a JSON `path`: up to 200 members of that object or list from `offset` on (0 when left out; a
negative `offset` is refused with HTTP 400 `bad_request`), each with its `key`, `label`, `kind` and `raw` value, or
`count` for an object or list. `means` names what a value stands for when it is the ID of something
known (`{"kind": "Item", "text": "…"}`), and `readOnly` or `min` and `max` mark single fields with their own rule,
the same limits the World tab keeps to: maximum health is read-only; health is 1 to 250; the criminal profile is -100
to 4 and its level is read-only; the relationship stays within the story's caps and is read-only while the story has it locked or switched
off, and those caps and flags are read-only themselves; the skill slots of a character's attributes go up to 99 and
slot 24 to 100, and its capacity bars (slots 0 to 3 and their copies 30 to 33, which the World tab sets with their stats
rows) and running meters (slots 17 and 23) are read-only; an armour part's fArmour goes up to its fMaxArmour, and
fMaxArmour up to 150. FogOfWar is read-only (the World tab reveals the map), and so is ScriptCharacterPhysique (the
World tab sets the levels in it).

## POST endpoints

| Path | Body | What it does |
|---|---|---|
| `/api/discover` | none | Sweeps this computer's networks for Garlic SaveMgr consoles (`garlicmgr.discover`), answering `{"consoles": [{"url", "host", "name", "gtaSaves"}]}` |
| `/api/console` | `{"host": "http://192.168.1.20:8082"}` | Probes that address (`garlicmgr.probe`), makes it the console in use and returns the state. `host` may be the full URL or just the address; port 8082 is assumed |
| `/api/console/last` | none | Selects the console used last (`last_console.json`) when it answers, as `/api/console` does: `{"found": true, "state": …}`, else `{"found": false}` |
| `/api/console/forget` | none | Forgets the console in use (the console itself is untouched) and returns the state |
| `/api/download` | none | Mounts each GTA VI save of the chosen account through Garlic SaveMgr, reads the mounted folder's zip, decodes the game's container with the key file and keeps the JSAV: the download. Saves the console can't show are left out as `skipped` |
| `/api/choose-account` | `{"owner": "<account id>", "title": "<title id>"}` | Answers the download's question when the PS5 has more than one GTA VI save folder (several accounts, or one account with GTA VI from two store regions, issue #159): while the job's stage is `choose_account`, `job.accounts` lists one `{id, name, title, region, savedAt}` per account and title ID (`region` as in `state.titleCopy`, `savedAt` when the PS5 last wrote that folder or `null`) and only those pairs are accepted. `title` may be left out when that account has one. Only that one save folder is downloaded, edited and sent back |
| `/api/stunt-edits` | `{"file": "…", "groups": ["jumps", "base", "bridges"], "options": {"challenges": true, "basePar": true}}` | The stat edits that mark those stunt types found and completed, for the page to add to `stats`. When every stunt of a kind is done, the county counters of Progress > Stunts too (stunt jumps 55 / 17 / 13 / 16 / 29 and under-the-bridge flights 67 / 35 / 32 / 17 / 51 for Vice-Dale, Mariana, Leonard, Lummox and Kelly). `options`, each off unless `true` and not on the page yet: `challenges` (stunt jumps done with their challenge: `completionstate` 3, `stuntjumpchallengescompleted.stuntjumps` and, once all 130 are, its county rows; as the game writes them, not tested on a PS5 through this code) and `basePar` (experimental: base jumps under par time, `completionstate` 3, `partimecompleted` and `partimescompleted.basejumps`; no base jump played in the owner's saves). No best-run times or distances are written. Another key or a value that isn't a boolean is dropped |
| `/api/preview` | `{"file": "…", "stats": [...], "completion": {...}, "guns": {...}, "items": {...}, "garage": {...}}` | Works out the 100% checklist as it would be after these edits, without writing anything: `{"ok": true, "overall": {...}, "lines": [{key, value, of, percent, done}]}`, or `{"ok": false, "failed": [part names]}` naming the parts that fail on this save (`guns`, `items` and `garage` among them). Garage cars a compendium doesn't list yet are added to it, which can move the figure |
| `/api/cloud-fix` | `{"files": ["sdimg_…", …], "selectionId": "…"}` | Check my saves for cloud problems (1.51.0): re-packs the named saves of the open download, each one the check (`GET /api/cloud-check`) flags and can fix, for PS Plus cloud (CE-100028-1). Each is encrypted again from its decrypted folder with its save file unchanged, through the send-back's own steps (room to stay packed, 1.49.0; param.sfo declaring the image, 1.50.0), and is then ready to send back like an edit (`readyToUpload`, its `changes` one line, "Re-packed for PS Plus cloud"). A job: `{"job": id}`, stages `repacking`, `encrypting`, `importing`, `ready_to_upload`. Refused with `cloud_not_fixable`, before anything is encrypted, when a save isn't flagged, is already edited or re-packed, or has a problem a re-pack can't fix; `selection_changed` for another download |
| `/api/patch` | `{"slot": "…", "money": [...], "ammo": [...], "stats": [...], "guns": {...}, "items": {...}, "consumables": {...}, "missingAmmo": {...}, "outfits": {...}, "garage": {...}, "fixVariants": true, "completion": {...}, "world": {...}, "raw": [...]}` | Applies every edit for one save to its original, re-encrypts it and gets it ready to send. `guns` the Ammo tab's guns to add (below), `items` the Wardrobe and gear section's items (below), `consumables` the Ammo tab's consumables to fill (below), `missingAmmo` ordinary ammo types to add at a full load (below), `outfits` the Wardrobe and gear section's saved outfits (below), `garage` the Garage section's cars and properties (below), `fixVariants: true` makes the weapon variants the characters own equippable (their unlock state to 15, as above; for saves an older version added variants to; refused with `save_unlock_layout` when the lists aren't as expected), `completion` holds one choice per part (see the Completion tab, and the cheats below), `world` the World tab's edits (below), `raw` single Save data values. An Autosave edit that would make the save bigger than its `sizeLimit` is refused with `save_autosave_too_big`, whatever it changes. A `slot` that isn't open is refused with `bad_slot` before any job starts (1.53.0) |
| `/api/patch-many` | `{"items": [{"slot": "…", "money": [...], …}, …]}` | Saves several saves' edits in one job, one save after the other (at most 32, each save once). Each item is what `/api/patch` takes. While it runs, `job.slotFile`, `job.slotIndex` and `job.slotCount` say which save it is on. A save whose edits change nothing is passed over; any other refusal stops the job there (its `detail` ends with `(save n of N: file)`), and the saves before it stay saved |
| `/api/copy-edits` | `{"from": "…", "to": ["…", …], "edits": {"money": [...], …}}` | Matches one save's edits to other saves, without writing anything: `{"results": {"<file>": {"edits": {...}, "count": 3, "skipped": [{part, label, why}]}}}`, or `{"error": "<code>"}` for a save it can't do. Each edit goes to the same thing in the other save: a money edit to the same account or wallet (bank, Family Savings, bed stash or a character's cash), at most that save's `max` (its extra stacks and the BuckMe limit fix only where it has them); an ammo edit to the same ammo type of the same character, at most its full load; a stat edit to the same stat (its base, qualifier and owner hashes). World and Completion choices are copied as they are, guns only the ones that save offers, and items only the entries that save can still take (one it refuses is named in `skipped` with its code and a `count`). A `consumables` edit keeps, per character, the consumables that save's character has fewer of than the most (`"all"` becomes those ids); a character whose inventory that save can't change is named in `skipped` with the reason. A `missingAmmo` edit keeps, per character, the ordinary ammo types that save's character doesn't carry yet (`"all"` becomes those ids). An `outfits` edit keeps, per character, the outfits whose slot is empty in that save (`"all"` becomes those ids); one it has already is dropped, one whose slot holds another outfit there is named in `skipped` (`slot_in_use`, with a `count`), and a save whose saved outfits are laid out otherwise is named with `outfits_layout`. A `garage` edit is copied without any `spot`, since a spot belongs to one save's garages: each car goes to the first free spot of that save's garages, and the properties, edition cars and models that save has already are left out (garage.py would skip them); `experimental` goes along only when a property needs it. A Standout add needs a new explicitly chosen garage spot, so it is left out with `standout_needs_spot`. Its `plates` aren't copied (they name one save's own cars); a car added with a `plate` keeps it. Save data (`raw`) edits are never copied. Each save's edits are tried on a copy of it, the Autosave's within its `sizeLimit` (`autosave_too_big` otherwise), and a part it refuses is left out, named in `skipped` with the reason |
| `/api/restore` | none, or `{"slot": "…", "selectionId": "…"}` | Puts the original saves back, ready to send. With `slot`, only that save's original goes back and only its edits are forgotten (its `applied` and `changes`); the other saves keep theirs, and `job.slotFile` names it. A `slot` that isn't in the open download is refused with `bad_slot`, and a `selectionId` that isn't the open one's with `selection_changed` |
| `/api/local-open?name=…` | The decrypted file (`application/octet-stream`, up to 32 MiB) | Opens a decrypted save file (`SARC0001`, `memory.dat`) on its own; see [Saves on this computer](#saves-on-this-computer) |
| `/api/local-reopen` | `{"id": "…"}` | Opens a file saved on its own again |
| `/api/local-close` | `{"selectionId": "…"}` | Closes the file open on its own, and brings back what was open before |
| `/api/local-delete` | `{"kind": "edited" \| "download" \| "recovery", "id": "…"}` | Permanently removes a saved local edit, a download (latest or earlier), or a recovered copy from this computer (loopback only) and returns `{"ok": true, "state": ...}` |
| `/api/open-history` | `{"session": "…"}` | Opens an earlier download of the PS5 chosen, or a recovery copy of one |
| `/api/open-backup-slot` | `{"backup": "…", "name": "…"}` | Opens a save of a download on its own, before a PS5 is chosen |
| `/api/recover-slot?file=…&source=…&selectionId=…` | The decrypted file | Starts a `recover` job: the file into that save of the open download |
| `/api/upload` | optional `{"to": "<account id>", "all": true}` | Starts sending the save back: mounts each save of the download through Garlic SaveMgr and writes the edited container into it; saves that weren't edited are left as they are (the console keeps its own copy). `to` writes to another account on the console instead. `all` writes every save, edited or not: an unedited one goes back with the very container the console sent (`orig/<image>`), which is the Upload / Save step's "upload the saves as they are"; without it, nothing edited is refused with `nothing_to_upload` |
| `/api/cancel` | none | Stops the current task |
| `/api/quit` | none | Closes Save Garage (refused while a transfer is running) |
| `/api/update/check` | none | Checks GitHub for a new version now, in the background (a check less than 10 s after the last one, or while one runs, is skipped). Answers `state.update` |
| `/api/update/settings` | `{"auto": false}` and/or `{"skip": "1.49.0" \| null}` | Turns automatic updates on or off, saved as `autoUpdate` in `config.json` in the data folder (its other settings are kept). Turning them off ends a download it started on its own and drops what it staged; a version the user chose (`/api/update/install`) stays. `skip` saves `skipVersion` (null takes it out): that version isn't downloaded or installed on its own, a download of it ends and a staged copy of it is dropped. Answers `state.update`; `bad_request` for anything else |
| `/api/update/install` | none | The update prompt's Update and restart: gets the latest version ready (downloads it with every check a download always has, also with automatic updates off or the version skipped, or marks the one downloading or staged), then the page calls `/api/update/restart`. Answers `state.update`; refused with `not_installable` when this copy can't install it (`action` `download`) and `no_update` when no newer version is known |
| `/api/update/restart` | none | Starts Save Garage again, so the staged update installs; answers `{"ok": true}` first. Refused with `busy` while a task runs and `no_update` when nothing is staged that may install (automatic updates on, or the version chosen with `/api/update/install`) |
| `/api/xbox/…` | raw bytes or JSON | Xbox-format saves, experimental and not tested on an Xbox yet: see [Xbox saves](#xbox-saves-experimental-not-tested-on-an-xbox-yet) |

Each edit names the value it replaces (`value`) and the new one (`newValue`); an edit whose `value` no longer matches
the save is refused. A money edit is `{"inv": 0, "idx": 384, "value": 85000, "newValue": 500000}`, and a value above the
item's `max` is written as `max`. A bank edit with `"stacks": true` goes up to `maxStacks` instead, putting what is past
the bank's own boxes in extra $85,000 stacks (experimental: the game may not let you spend them), and a BuckMe pending
edit with it goes up to its `maxStacks` in larger ledger chunks (experimental); `stacks` must be `true`
or `false` (HTTP 400 otherwise). A lower bank balance is always written and empties the stacks it no longer needs, so an
edit without `stacks` brings a bank that is in stacks back within its own boxes. `"repair": true` on a bank change (`true`
or `false`, bank only) also takes those Family Savings boxes and their money rows out of the bank once they are empty,
so BuckMe's limit is the game's own again; with the same amount it changes nothing else. A money edit keeps the
save's money stats in step: a bank edit the character's `moneyownednowbank` (checking) and `moneyownednow` (cash plus
checking), a Family Savings edit `moneyownednowsavings`, a bed stash edit any protagonist's `moneyownednowstash` that
matches the old stash balance (moving their `moneyownednow` by as much), and a cash edit the character's own
`moneyownednowpocket` (never the other character's, even when both hold the same amount), moving their `moneyownednow`
by as much. The stats are found by these names in the save's stats; a save that doesn't name them has them at 262, 274,
275, 266 and 265. An
`idx` is always the row as the save was downloaded: the ammo edits and the cash edits go in before the bank and Family
Savings edits, since the BuckMe limit fix takes rows out of the inventory and the rows after them move. Errors
come back as HTTP 409 `{"error": "<code>", "detail": "…"}`. `/api/download`, `/api/patch`, `/api/patch-many` and
`/api/upload` talk to the console through Garlic SaveMgr, so they are refused with `console_not_found` until a console is
chosen and answers.

### Download and send-back errors

A job that fails ends with `job.status` `error` and `job.error` `{"code": "…", "detail": "…"}`.

- `console_not_found`, `console_offline` and `console_timeout`: Garlic SaveMgr didn't answer, or the address wasn't a
  Garlic SaveMgr.
- `garlic_unreachable`, `garlic_http_error`: it answered with an error (the HTTP status is in `detail`).
- `no_gta_save`: it lists no GTA VI save for that account.
- `decrypt_failed`: a save's container couldn't be decoded with the key file (the save names are in `detail`); it is left
  out as `skipped` when others can be read. `story_slots_empty` when every save was empty.
- `incomplete_backup`: the original containers in `orig/` don't match the hashes kept with the download, so nothing is
  written to the console.
- `no_session`, `nothing_to_upload`, `bad_slot`, `selection_changed`: the page asked for something that isn't open.

A send back writes only the saves that were edited; the console keeps its own copy of the rest. Each save is mounted,
written and unmounted in turn; `job.progress` says how many of them are done.

### The World tab's edits

```jsonc
"world": {
  "time": {"hour": 21, "minute": 30},       // the date stays the same
  "health": 250,                            // 1 to 250
  "armour": "full",                         // every armour part of both characters up to its maximum
  "fog": "known",                           // reveal every map region Save Garage knows; or {"leave": "maroonkey"}
  "lucia": {"meter": "full", "skills": 99, "profile": -25.0, "vest": true},
  "jason": {"skills": 60},                  // any of the four, for either character
  "relationship": 69,                       // within the story's caps
  "levels": {"lucia": {"muscle": 4, "cardio": 3, "focus": 3}, "jason": {"cardio": 1}},   // counted from 0
  "growth": {"lucia": {"specialabilitymax": 100}, "jason": {"healthmax": 100, "staminamax": 100,
             "meleestaminamax": 100, "specialabilitymax": 100}},
  "radio": {"unlock": "music"},             // or "all": VCRR's talk episodes too (experimental)
  "contacts": {"restore": ["d3d89735"], "add": ["0f450ed3"]}   // ids from GET /api/world's contacts (experimental)
}
```

Every key may be left out, and every edit is checked against the save before anything is written:

- `radio` turns the locked rows of ScriptRadioFlow's track list to true where they stand (`music`: every station but
  VCRR; `all`: VCRR's talk episodes too), and nothing else.
- `contacts` gives a contact the story took off the phones the phones game-written saves show it on (`restore`), or
  appends a contact row the save lacks with those phones and, when game-written saves give it one, its sorted row in
  section e576e2f2 (`add`). Refused: `unknown_contact`, `contact_not_offered` (detail: the id).

- `fog` appends each known region the save lacks, the way the game writes one, and never changes, removes or moves
  an entry, and sets the 'Region visited' stat of every named region to true, as in every game-written save that
  reveals the whole map. `{"leave": "<key>"}` does the same for all but one named region the save hasn't visited and
  whose map entry it doesn't have yet (`key` from `namedRegions`, one with `revealed` and `visited` both false): its map
  entry isn't added and its stat stays false, so the game uncovers it when the player goes there. Its fog stays as the
  save has it: of the smaller map cells, only those a game-written save showed uncovered while that region wasn't on
  its map yet are added (engine/fogleave.py), so a few cells near it can stay covered too. A region already on
  the map can't be covered again (the save doesn't say which of the smaller map cells belong to it), so on a save whose
  map has every named region `leaveDefault` is null and there is none to leave. It is refused when the map data's
  version isn't 9 (`fog_version`), an entry has other keys, a type other than 1 or 2 or a known region with the other
  type (`fog_entry`), a region is listed twice (`fog_repeat`), the region to leave is visited already
  (`fog_leave_visited`), or it is on the map already (`fog_leave_revealed`).
- `meter` fills attribute slot 24 to 100; `skills` raises slots 9, 10, 13, 14, 15, 19, 20 and 35 to the value given
  (1 to 99). Both only ever raise, and slots 17 and 23 are never written. `player.py` never touches the core slots
  0-3 and 30-33; `growth` below writes four pairs there. The attributes must have their 37 values (`attributes_layout`).
- `profile` sets the criminal profile, -100 to 4, written as the game writes it (float32 with six decimals). Higher is
  better: on a PS5 +4 read as Professional and -24.2 to -27 as Hardened (someasshole's TwistIt research). Save Garage's
  write of +4 is tested on a PS5 for Jason, who then showed Professional; Lucia set to +4 still showed Irredeemable, so
  her profile may stay where the story holds it, as the relationship's limits do (`risk.profile` is per character:
  `{"jason": "tested", "lucia": "experimental"}`).
- `vest` gives the vest a character owns its armour when that character has none: armour part 1 becomes 150 of 150
  and the outfit's cached-armour flag true. The vest isn't put on (its wardrobe row and the outfit stay as they are),
  and the game shows armour only while the vest is worn, so the player puts it on at a wardrobe in the game. Refused
  when the character has no vest in the wardrobe (`no_vest`) or the vest's state is `unknown` (`layout_changed`); a
  vest with armour already, worn or stored, is left as is. Tested on a PS5 after title update 930.087.001: with the vest
  put on at a wardrobe, the armour shows.
- `relationship` is refused while the story has it locked (`relationship_locked`) or switched off
  (`relationship_disabled`), and outside its caps (`out_of_range`). Its level isn't changed.
- `levels` sets strength (`muscle`, 0 to 4 for Lucia, 0 to 3 for Jason), `cardio` and `focus` (0 to 3), counted from 0
  as the save keeps them (the game shows them from 1). Jason's strength stops at 3 because a 4 written into the save
  was reported stuck in the game; a save already holding it is repaired by setting 3 (the `repair` choice `read` gives). Both copies are written: the character's record in ScriptCharacterPhysique, which the game
  reads when the save loads, and `currentlevel` in the stats, with `numlevelups` for cardio and focus so that ups minus
  downs still gives the level. A level that changes has its progress points set to 0. Strength's progress in quarter
  levels (`$0x98a91935` in the same record; the level is that value divided by 4, rounded down, in every game-written
  save) is set to 4 times the level, the start of it, unless it is already inside the level; a save an older version
  left at strength 4 with 0 is put right when strength is set again. Refused when a record or stat isn't where Save
  Garage expects (`levels_layout`). From 1.53.0, in a save whose record and stats hold the weight, `$0x98a91935` is the
  body value, 4 x strength + weight (0 to 3), which the game only moves when a level moves. Every strength or weight
  write (`muscle`, `weight` 0 to 3, or `body`: n, "Repair body after an edit" at strength n keeping the record's
  weight) writes the body as a game-written save holds it: the strength in both copies, the weight in the record and
  the stats (`numlevelups` so that ups minus downs gives it), `$0x98a91935` = 4 x strength + weight from those levels,
  the strength and weight points 0, and a level that moves has its sessions counter (`$0x9e5680ec` strength,
  `$0x62d12a89` cardio) set to 0, as the game does at a level-up. `body` and `muscle` together must be the same level;
  `body` or `weight` on a save without the weight is refused (`levels_layout`). The result is read back and must agree
  in every copy (`verify_failed`). `weight_withdrawn` refuses a `weight` choice when `weightOffered` is false.
- `growth` sets a health, stamina, melee-stamina or focus capacity (0 to 100), the length of the bar rather than the
  level. All four copies are set alike: attribute slots 0-3 and their repeats at 30-33, plus the `points` and `rank`
  rows in the stats. A game save can hold different values in those copies; in that case all four are set to the
  chosen value. Refused when a copy is missing or not an int in range (`growth_layout`). The game kept 100 after a
  PS5 loaded an edited save and wrote it back.

Out-of-range values are `out_of_range`, wrong types `bad_value`, and unknown keys in a character's object
`bad_request` (other keys of `world` are ignored); in the job's error they carry the `save_` prefix. Applying the
same edits again changes nothing.

A `save_bad_request` from any part of a patch (1.51.0) says which part and what in it: `job.error.part` is the part as
the body names it (`garage`, `items`, `outfitEditor`, `equip`, `completion.missedEvents`, `world.teleport`,
`world.lucia`, ...), `job.error.field` what was refused (the refusal's own detail, the check's error such as
`KeyError: 'character'`, or else the engine line, `garage.py line 1533`), and `job.error.detail` both with the engine
line: `garage: add[0]: ... (garage.py line 1533)`. The page names the part in its message and shows the field.

### Guns to add (Ammo tab)

```jsonc
"guns": {
  "lucia": ["5ea6e528", "c24e18bf"],              // verified weapon ids from guns.characters[].offered, or "all"
  "jason": "all",
  "experimental": {"lucia": ["5dd5e66d"]},        // experimental recipes from guns.characters[].experimental, or "all"
  "copy": {"jason": ["a4c51aae"]},                // guns to copy from the other character (guns.characters[].copyable), or "all"
  "legendary": {"lucia": ["555e2464"]},           // reward and ex-con finishes (guns.characters[].legendary), or "all"
  "standout": ["b45b016e"]                        // 1.53.1: standout weapons for both characters (guns.standout.weapons), or "all"
}
```

Each gun a character doesn't have (no row of that weapon in its weapons list) is added the way the game writes a gun
you buy, row for row as the game itself wrote bought guns in a save: the weapon row under the character's weapon
container, its `_001` kit and default `regular_01` parts under it, their ParentGuids and Items entries, and the weapon in
OwnedWeaponsHistory (not for the grenade and sticky bomb, which the game leaves out). The grenade and sticky bomb come
with the ammo row the game added with them (5 and 4). `experimental` adds additional weapons whose default kit and parts
come from game-written saves (or verified recipes evidenced only for the other character); `copy` copies a weapon from
the other character's weapon container together with its kit(s) and main-list parts/attachments (preserving quantities
and equipped flags) into the target character's weapon container, without removing it from the first character. Both
`experimental` and `copy` are experimental and not tested on a PS5 yet. A weapon the compendium knows and doesn't list
yet is added to it, with its counters, and the 100% figure is worked out again. Nothing a character has is changed: guns
it has are skipped, so the same edit applied again changes nothing. No money is spent, and the purchase counters stay as
they are.

Refused, with nothing written: `guns_layout` (the inventory isn't shaped as the game writes it: InventoryId, list
columns, one character root with one weapon container, a sorted OwnedWeaponsHistory), `inventory_damaged` (a Guid used
twice, Items not listing every row exactly once, a parent index that dangles or a ParentGuids entry without a child),
`item_limit` (Items would pass `itemMax`, 5,328), `not_offered` (a
gun that can't be added to that character), `bad_request`, `verify_failed` (the result isn't the old inventory plus
exactly the new rows), `weapons_lost` (a weapon, kit or part the save held would be gone or changed). An inventory with more than 4,095 Items entries is not `inventory_damaged`: the game itself wrote
4,850 for one character.

### Items to add (Wardrobe and gear)

```jsonc
"items": {"add": [
  {"owner": "lucia", "item": "324ecb8c"},                       // a garment, an appearance item, a phone mod or a weapon
  {"owner": "jason", "item": "298d4e30"},                       // a weapon: its kit and factory parts come with it
  {"owner": "jason", "item": "0c05c5c7", "gun": "298d4e30"},    // a part, camo or metal finish: on that gun
  {"owner": "lucia", "item": "2f1c94e7", "gun": "298d4e30"}     // an edition kit ("gun" may be left out when it fits one gun)
]}
```

Ids are the catalogue's (8 hex digits, `0x` allowed). Every entry is added the way research_scratch's inventory notes
describe the game writing it, in the inventory section only (and the compendium for weapons):

- clothing, accessories and the game's own piercings: a wardrobe-list row under the wardrobe container (quantity 1, not
  equipped, wear status 0); makeup, nail polish, toenails, grillz, the other piercings, hair and tattoos: a main-list row
  under the wardrobe; phone cases, tints, wallpapers and ringtones: a main-list row under the phone mod container;
- a weapon: as the Ammo tab adds a gun, row for row: the weapons-list row under the weapon container, its standard kit
  (equipped) and the kit's factory parts (fitted) from `guns[weapon]` in the catalogue, the weapon in
  OwnedWeaponsHistory (not a thrown one) and, when the compendium knows it and doesn't list it yet, in the compendium
  with its counters (the 100% figure is worked out again); a thrown weapon comes with its ammo row (grenades 5, sticky
  bombs 4, molotovs 5, flash grenades 5);
- an edition kit: a main-list row under the gun, not equipped (the kit in use stays as it is), and in the compendium
  when it knows the kit; a gun's standard kit the gun lacks: the kit with its factory parts, equipped only when the gun
  has no kit in use;
- a part, camo or metal finish: a main-list row under the gun's standard kit, not equipped (the part fitted stays);
- the unlock lists (CodeSaveBlocks 6df5d2cf and 7f587594, UnlockItemHashArray and UnlockItemPackedDataArray): every weapon
  variant (a kit that isn't a gun's standard kit) the characters own gets state | 15, the state the game gives every
  variant you own, so the weapon locker equips it. Only those state tokens change; an id is never added, moved or
  lowered, and guns, standard kits, parts, camos and metal finishes keep their state (for them it doesn't follow
  ownership). The lists hold one state per id for the whole save, not one per character. The Ammo tab's guns and armory
  switches do the same. PS5-confirmed by Necrul (0 to 15 made two added variants equippable). Every garment the
  characters own that is listed at state 0 gets 15, the state the game gives a garment it hands out; at 0 the wardrobe
  doesn't show it. A garment in neither list, or at another state, is left alone. Lists that aren't as expected are
  left alone.

Each new row is registered in Items as `(row << 4) | list`, and a new parent (a new gun or kit) goes into ParentGuids
with its first child. New GUIDs keep the console's high 32 bits (those of the save's `sp_player` row) and count up from
the highest GUID of that console in any inventory, skipping any value in use, so a new gun's rows have consecutive GUIDs
as a bought gun's do. Anything a character already has is skipped (a garment or appearance item anywhere in its
inventory, a weapon in any weapons-list row, a kit on that gun, a part under that gun's standard kit), so applying the
same edit again changes nothing. A part, camo, finish or kit needs its gun, owned or added in the same edit; a part,
camo or finish also the gun's standard kit, owned or added in the same edit. The section's text is changed in place
(values appended to each column), never re-serialised; the result must be the old inventory plus exactly the new rows,
or nothing is written. The log has one line per character, `{"what": "items", "label": "Items added (Lucia)", "to": 29,
"added": {kind: count}, "skipped": {"has": 3}, "rows": 59, "items": [247, 306], "history": 2, "bytes": 7104}` (`bytes`,
on the first line, is what the whole save grew by), then the compendium's and the checklist's lines, then, when a weapon
variant the characters own (this edit's or an earlier one's) wasn't at the owned state yet, `{"what": "items", "step":
"variant_unlock", "label": "Weapon variants made equippable", "to": 2, "ids": [...], "states": {"520e3438": [0, 15]},
"owners": {"520e3438": ["lucia", "jason"]}, "unlisted": [...]}` (below). Tested on a PS5
after title update 930.087.001 for clothing: the clothing "Add everything" adds shows in the wardrobe once the save
loads, with 4,273 Items entries for Lucia. The other items, and whether everything stays after the game saves and
loads again, aren't tested yet.

Refused, with nothing written: `inventory_damaged` (as for the guns), `items_layout` (the inventory isn't shaped as the
guns need it, or the wardrobe list's columns, or a container an item goes under, aren't as the game writes them), `item_limit` (an inventory would pass
5,328 Items entries), `not_offered` (not in the catalogue, not for that character, or not for that gun), `gun_not_owned`
(a part, camo, finish or kit for a gun the character has not got and isn't added in the same edit), `guid_overflow`
(no GUID left in the console's range), `bad_request`, `verify_failed`. In the job's error they carry the `save_` prefix.

Left out, the rest written (1.52.1): a part, camo or finish for a gun without its standard kit (one held with only a
reward or story kit, or one another tool or an earlier Save Garage wrote that way) is never written, and the log
gets `{"what": "items", "step": "no_base_kit", "label": "Gun parts left out (Lucia), no standard kit to fit them on:
Kozlov KVGA-12", "to": 35, "leftOut": 35, "guns": [...], "parts": [{"item", "gun"}]}`. Until 1.52.0 this refused the
whole save as `no_base_kit`.

### Consumables to fill (Ammo tab)

```jsonc
"consumables": {
  "lucia": ["11b52f05", "2d06662e"],        // consumable ids from consumables.characters[].consumables, or "all"
  "jason": "all"
}
```

The four consumables are Adrenaline (`11b52f05`, `consumable_pocket_bullshark_001`), Zombix (`2d06662e`,
`consumable_pocket_pills_001`), Cigarettes (`3c9c3511`, `consumable_pocket_cigarettes_001`) and the Macizo Cigar
(`2c9435b6`, `consumable_pocket_cigars_001`). A character carries each as one row of its inventory's main list at
`slotid_pocket`, under its own `character` row, holding how many it has; buying more raises that row's quantity, and
one that is used up has no row. Each chosen consumable is set to the most a character carries: 3, 5, 40 and 3. The
save keeps no limit for them (no column, stat or upgrade does), so these are the highest amounts the game has written
on its own rows, never exceeded, in the owner's game-written saves and in two finished saves from other consoles. They
are the same for both characters from the first story save on. A character with fewer gets its row's quantity raised
in place; one with none gets a row as the game writes one: under its `character` row at `slotid_pocket`, holding the
most, not equipped, registered in Items as `(row << 4) | 1`, with a GUID of the console's (as for items). One at the
most, or above it, is left as it is, so the same edit applied again changes nothing. Nothing else changes: no money,
no stat and no other row. Other pocket items (the vape, the Manifesticks, the kits and packs) aren't offered, because
the game hasn't been seen saving the most of them; food and drinks are kept at the safehouse, not carried. The log has
one line per consumable changed: `{"what": "consumables", "label": "Adrenaline (Lucia)", "from": 1, "to": 3,
"character": "lucia", "item": "11b52f05", "added": false, "items": [281, 284]}` (`added`: a row was added; `items`:
the character's Items entries before and after). Tested on a PS5 after title update 930.087.001 for Lucia's
Adrenaline and Zombix; Jason's consumables, and Lucia's Cigarettes and Macizo Cigars, aren't tested yet.

Refused, with nothing written: `inventory_damaged` (as for the guns), `consumables_layout` (the inventory isn't shaped
as the guns need it, or a consumable's pocket row isn't one main-list row under the character's row holding at least
1), `item_limit` (an inventory would pass 5,328 Items entries), `not_offered` (not one of the four), `guid_overflow`,
`bad_request`, `verify_failed`. In the job's error they carry the `save_` prefix.

### Missing ordinary ammo to add (Ammo tab, experimental)

```jsonc
"missingAmmo": {
  "lucia": ["0fbfda6f", "64356159"],        // ammo ids from missingAmmo.characters[].missing, or "all"
  "jason": "all"
}
```

Adds ordinary ammo types a character doesn't carry yet (from the ten standard types whose full loads are known: pistol,
revolver, SMG, assault rifle, shotgun, sniper rifle, tactical rifle, machine gun, minigun and small game rifle). Each
chosen missing type gets one main-list row under the character's `character` row at `slotid_ammo` holding a full load,
not equipped, registered in Items as `(row << 4) | 1`, with a GUID of the console's (as for items and consumables).
Types the character already carries are skipped, so applying the same edit again changes nothing. Nothing else changes:
no stat, no money and no existing ammo row. Grenades and sticky bombs are left to `guns` (so they aren't added without
their weapon rows), and RPG / speargun ammo aren't offered because their full loads aren't known yet. The log has one
line per added ammo type: `{"what": "missing_ammo", "label": "Small game rifle ammo (Lucia)", "from": 0, "to": 200,
"character": "lucia", "type": "sporting", "item": "0fbfda6f", "items": [281, 282]}`. Experimental, not tested on a PS5
yet.

Refused, with nothing written: `inventory_damaged` (as for the guns), `ammo_layout` (the inventory isn't shaped as the
guns need it, or a standard ammo row isn't one main-list row under the character's row holding at least 1), `item_limit`
(an inventory would pass 5,328 Items entries), `not_offered` (not one of the ten standard types), `guid_overflow`,
`bad_request`, `verify_failed`. In the job's error they carry the `save_` prefix.

### Saved outfits (Wardrobe and gear, experimental)

```jsonc
"outfits": {
  "lucia": ["l-563e915a", "l-ca6379ea"],    // outfit ids from outfits.characters[].outfits, or "all"
  "jason": "all"
}
```

Copies saved outfits found in two finished third-party saves into Lucia's and Jason's empty outfit slots. Thanks to
slaysohard on Discord for the mega save they come from.

Where they are: section PlayerAppearance `9653b39d`, `CodeSaveBlock` / `$0x9653b39d` / `PlayerSavedOutfits`
`$0x32fe6867`, one entry per character (Jason, then Lucia). Each entry's `SavedOutfits` `$0x05d6ce7c` holds 31 records,
one per slot, with the same 31 slot keys in the same order in every save:

```jsonc
{"$key": "0x563e915a",                                          // the slot
 "$0xfb5bb20d": [{"$0x65121749": {"$data": "0x62c270c5"},       // IncludedKits: KitName, the garment's item hash
                  "$0x3eaddcd7": {"$data": "0x44e21c90"}}, …],  //   and StateName, how it is worn (BASE)
 "$0x890aca98": [],                                             // KitPedDefinitions, empty in every save
 "$0xce95106e": {"$data": "0xc0d82033"},                        // WardrobeName: a game text label ("Dirt Bike"), or 0
 "$0xd690d968": 0}                                              // 0, or 1 on one outfit: meaning unknown
```

11 of the 31 slots hold saved outfits: in every save each holds either the empty record (no garments, WardrobeName 0,
flag 0) or a named outfit, which may have no garments left (the game drops the ones it rejects at a load). The game names an outfit a player saves "Outfit" (`cbe62f7c`). The other 20 slots are the
game's own (the outfit being worn, story outfits, sets of dozens of garments) and are never named or touched.

The outfits offered are the mega save's 11 named outfits a character; 9 a character are the same record in the same
slot in the "100%" save (`src` `both`). Jason: Dirt Bike, Football, Jumpsuit, Officer XXX, Mascot, Soldier, SWAT, Diver,
Nudist, Police and Costume Party. Lucia: Dirt Bike, Lingerie, Stripper, Diver, Jumpsuit, Waitress, Colossus,
Nudist (twice) and Police; her Officer XXX (`l-ca6379ea`) was offered up to 1.47.0 and taken out in 1.48.0, and a pick of
it kept from an older version is skipped with a note (`outfits.RETIRED`). Jason's Officer XXX stays. The names are the game's text for their labels. The 100% save's only other one, its
player's own everyday outfit, is not offered.

What it changes:

- First, the chosen outfits' garments that are catalogue clothing for that character and that it lacks are added to
  its wardrobe the way the Wardrobe adds them ([Items to add](#items-to-add-wardrobe-and-gear), within 5,328 Items
  entries). Most of the garments are costume pieces that no save holds as an item, the two source saves included: they
  can't be owned, and the outfit holds them as the source save does.
- Then each chosen outfit is written into the slot it has in the source save, and only when that slot holds the empty
  record exactly. The record's text is replaced by the source record's, byte for byte, and nothing else in the section
  changes: not the player's own outfits, not the slot being worn (`ActiveOutfitSlot`), not the other slots.
- A slot that holds anything else is left alone and its outfit skipped, so the same edit again changes nothing.

The log has a line per character with garments added, `{"what": "items", "label": "Items added for saved outfits
(Lucia)", "to": 2, …}` (as for items), then a line per character with outfits written: `{"what": "outfits", "label":
"Saved outfits added (Lucia)", "from": "", "to": 10, "character": "lucia", "outfits": ["l-563e915a", …], "names":
["Dirt Bike", …], "slots": ["563e915a", …], "garments": 57, "itemsAdded": 2, "notItems": 50, "bytes": 9023}`
(`garments` counts the outfits' garments, `notItems` those that aren't catalogue clothing; `bytes`, on the first
outfits line, is what PlayerAppearance grew by). Tested on a PS5 after title update 930.087.001, for Lucia and for
Jason: the outfits copied are listed in the game and can be worn. The page keeps them behind its Experimental switch.

Refused, with nothing written: `outfits_layout` (PlayerSavedOutfits isn't laid out as above: not the two entries in that
order with their usual keys, not the 31 slots in order, a record of another shape, a game slot named, an outfit slot
holding garments without a name), `not_offered` (not one of that character's outfits), `bad_request`, `verify_failed`,
and the items' refusals for the garments it adds (`item_limit`, `items_layout`, `inventory_damaged`, `guid_overflow`).
In the job's error they carry the `save_` prefix.

### Hoops and extra collectibles (Completion tab)

```jsonc
"completion": {"hoops": {"hoops": "all", "scored": true, "county_counters": "update", "map": "complete"}}
"completion": {"collectibles": {"categories": ["extras"], "experimental": ["extras"]}}
```

`map` (hoops) is `"complete"` (the default) or `"skip"`; anything else is `bad_request`. With `complete`, every county
whose hoops are all scored gets its map category completed the way the game ends a category (the record is removed and
the name goes into Discovered), also when no hoop is new; a county with some hoops scored is left as it is, and so are
Kelly, Leonard and Lummox while the save has no record of theirs. The experimental `extras` writes each gold doubloon
and meteorite still at zero as the game writes a pickup, (save time, 5, 1, 0), with `numcollected.collectibles` +1 per
piece, and with all 112 Ahol pieces found completes `streetartahol`. The pieces are not put in the pockets, and
`fenced.*` is never written. The log has `discovery_move` / `discovery_add` for each completed map category.

### Heist prep (Completion tab, experimental)

```jsonc
"completion": {"heistPrep": {"towers": 3}}
```

`heistPrep` in GET /api/completion reads ScriptHeist: for the bank and airport heists their `state` (`not_started`,
`started`, `active`, `done`), each board `step` (`required`, `done`; the bank's cell towers with `count` and `of`),
`finaleReady`, and `towers` (`count`, `canRaise`, `why`). The edit adds cell towers rigged in Hidden Charges (issue
#123) as the game writes one, a `{0, X}` and a `{heists_bank, X}` unlock, until `towers` are recorded. Only while the
bank heist is the active one, before its finale, with one or two towers recorded: otherwise `towers_not_now` (detail:
`not_active`, `heist_done`, `no_towers`, `all_towers`, `out_of_step`). A save with that many towers already is left
as it is.

### Robberies (Completion tab)

```jsonc
"completion": {"robberies": {"lines": ["bankjobs", "vaults"], "vaults": "likely"}}
"completion": {"robberies": {"locations": ["63149819"], "vaults": ["22c7ce5a"]}}   // single locations and banks
```

`lines` is `"all"` or a list of `bankjobs`, `paydayloans`, `smashngrabs`, `stickups`, `vaults`, `convenience` and
`liquor` (LIQUOR STORES, 14, Dutch Courage among them); `stickups` is `"convenience"` (the default) or
`"convenience_liquor"`. Choosing Dutch Courage (the liquor line, `"convenience_liquor"` or its id) on a save where
1.45.0 or earlier counted it as a convenience store moves that one count to the liquor stores; STICK UPS stays as it
is. Fast food joints are read only (the value the game writes for a fully hit one isn't known yet); STICK UPS still
counts them. `vaults` says which banks
get their vault marked: `"likely"` (the default: the five banks with a vault seen in game-written saves and the other
large banks, 13 in all, so VAULTS HIT reads 13 and the game should show 8 / 8), `"known"` (only the five), `"large"`
(the name versions 1.36 and earlier used, now the same as `"likely"`: the large banks alone missed Fleeca - Tequesta),
`"none"`, or a list of bank ids. Banks and payday loan stores are marked 0x80680 (fully hit with registers and safe
taken, as the game writes every one it fully hits), with `robbedtillsunique` / `robbedsafesunique` raised to match and
`robbedtills` / `robbedsafes` of those types never left below them; one already fully hit without them gets them when
its line is chosen. A vault on its own is written as the game writes a vault job, hit and vault without the fully-hit
mark; a bank that is also marked fully hit gets both. Kiosks, delis, gun shops and fast food joints are read only:
asking for one is refused with `not_offered`.

### Record optional tasks (Completion tab, experimental, PS5 saves only)

```jsonc
"completion": {"sidemissions": {"experimental": true, "tasks": "offered"}}
"completion": {"sidemissions": {"experimental": true, "tasks": ["0x02905077", "0x028f9e1c"]}}   // 1 to 400 content ids
```

`GET /api/completion` carries `sidemissions` on a PS5 save (not on Xbox, VIctory or Whiplash ones): `tasks[]` with
`id`, `title` (the game's text, or `null`), `kind` (`objective` or `mission`), `state` and `players`, plus `count`,
`records` (type 2 and 3 records) and `counter`. The catalog (`engine/sidemissionsdata.py`, built by
`tools/gen_sidemissions_manifest.py` from game-written saves) holds only ids the game recorded as optional tasks, never a
choice-group option or parent, a Missed events missable or a story record. `state` comes from the save: `offered` (its
objective at State 1 or 2, or for a side mission its map pin up), `withdrawn` (its objective at State 0: missed, or
another option taken), `not_offered`, `done`, or `refused` (a half-done shape the game doesn't write).

Each picked task must be `offered`; the write is the shape the game gives a finished task: its ScriptGameCompletion
record in signed order, its objective at State 3 with flags | 0x41 and out of the active list, its map entry's done bit
(or a new entry), its own `highestmedal` row 0 to 1, and `sidetaskscompleted` raised to the record recount with its
percentage and the 100% figure. Every other section stays byte for byte; the four written ones must parse to exactly the
expected result, or `verify_failed`. Refusals: `experimental_off` (no `"experimental": true`), `task_refused`,
`task_unknown`, `task_not_offered`, `task_withdrawn`, `ps5_only` (`save_ps5_only` on a save job). Tested on a PS5 by
NexusRisen (the save loads and plays); rewards, re-offers and side-mission strands are not tested.

### Cheats (Completion tab)

```jsonc
"completion": {"cheats": {"cheats": "all", "story_flag": false}}
"completion": {"cheats": {"cheats": ["1dbf68a3", "93c167e8"]}}     // unlock or tracker ids; story_flag is optional (false)
```

The Completion tab sends `{"cheats": "all"}` for Unlock all 62 cheats, with `"story_flag": true` when "Let me use them
before the story ends" is on (offered only while the save's marker isn't set), and `{"cheats": [], "story_flag": true}`
for that option on its own. It counts each part that changes the save as one change (a cheat the save has unlocked
already, or the marker on a save past the ending, isn't one), and leaves the cheats out of the checklist preview.

Unlocks the chosen cheats the way the game unlocks one (61 from EizoVoid's GTA-VI-61-CheatCodes-Unlocker, tested by its
author on a PS5, game 01.002.001, plus Super Jump's `0x5469bc9c`, `unlock_cheat_player_jump_super`). Each chosen cheat gets bit 2 of its state in the unlock lists (the `UnlockItemHashArray`
and `UnlockItemPackedDataArray` of CodeSaveBlocks sections 6df5d2cf and 7f587594; 0 becomes 2) and its tracker
completed (`isComplete` true and the empty parameter), the two things the game writes when a cheat's condition is met.
With `story_flag` true the story unlock marker (`ca39875f`, in the same lists) gets bit 2 too, which lets the cheats be
used before the story ends; the game shares that marker, so it can also show menus meant for after the story. After
the ending it is set already. Nothing else changes: each changed section must parse to the original with exactly those
values changed and every other section stays byte for byte the same, or the edit is refused. Applying it again changes
nothing. No counter or 100% line counts the cheats, so the checklist and the 100% figure stay as they are. Using a cheat
in the game turns off trophies and saving for that session (the game's own warning). Super Jump's unlock entry and Save
Garage's own run haven't been tested on a PS5 yet.

Each cheat that changed is a line of its own in the slot's `changes`, naming it: `{"kind": "stat", "label": "Cheat
unlocked: Drunk", "from": "", "to": "done"}` ("Cheat tracker completed: …" when only the tracker was left), plus
"Cheats usable before the story ends" for the marker. The engine's log entry (step `cheat` or `story_flag`) also
carries `cheat`, `id`, `tracker`, `state` (`[0, 2]`: before and after) and `trackerCompleted`. The Send back step
shows the "Cheat unlocked: …" lines of a save as one line with their count ("Cheats unlocked", 62 changes), and the
same for "Cheat tracker completed: …".

Refused, with nothing written: `cheats_layout` (the set isn't the 62 known trackers or a record isn't shaped as the game
writes it; or the unlock lists aren't an int_array and a char_array of the same length at the top of a CodeSaveBlocks
section, or one of the 62 ids or the marker isn't in them exactly once), `not_editable` (an id of another challenge),
`unknown_challenge` (an id that is neither), `bad_request` (another key, `story_flag` not true or
false, `cheats` not `"all"` or a list of 8-digit hex ids), `verify_failed`. Errors carry the `save_` prefix in the
job's error.

The older shape still works as before, `{"trackers": ["0c7d4ae2", "d40c07aa"]}` or `{"trackers": "all"}` (all 62):
it completes the chosen trackers only and leaves the unlock lists alone, which on a PS5 doesn't unlock the cheats.

### Garage: vehicles and properties

`savedit.apply(b, {"garage": {...}})` adds vehicles to garage spots and gives garages and properties
(`engine/garage.py`, data in `engine/garagedata.py`); the Garage section sends it as `garage` in `/api/patch`, and its
log lines (`what: "garage"`, with a `label`, `from` and `to`) become the save's `changes`, like the other features'.
Thanks to slaysohard on Discord for the mega save and the 100% save, which much of the catalogue comes from.
Experimental. Tested on a PS5 after title update 930.087.001 only for a car added with its donor record, which the
game delivered when asked; nothing else here is confirmed on a PS5 yet.

```jsonc
"garage": {
  "add": [
    {"model": "440851d8"},                              // Comet S2 at the first free spot, with its donor record
    {"model": "c1e908d2", "spot": "72254fb4:1", "record": "donor"},
    {"model": "9d0450ca", "record": "none"},            // a Maverick: never seen in a game-written garage
    {"model": "2bd3b846", "edition": true},             // the Vintage Vice City '55 Stanier, as the game writes it before delivery
    {"model": "0bba2261", "edition": true, "record": "donor"},  // the GTA+ Elegy, delivered (its garage comes with it)
    {"model": "16186345", "spot": "3ce76600:0", "record": "donor", "plate": "LUC IA1"},  // a Chavos XS with the plate LUC  IA1
    {"model": "1044926f", "police": true},              // a Tempesta with the police look (PS5-tested)
    {"model": "98f65a5e", "police": true, "variant": "a5088879"},  // the Enforcer Coquette (no "experimental" needed since 1.51.0)
    {"model": "36f2d2cf", "police": true, "variant": "28a11052"},  // the '19 Buffalo slicktop, the game's configuration 7
    {"model": "c1e908d2", "record": "donor", "mods": {"spoiler": "0ec11c84", "rims": "f94bc986"}}  // a Banshee with mods (experimental)
  ],
  "properties": {"give": ["3ce76600", "1d285cdb"], "ledger": true},
  "plates": [{"key": "958e300a", "from": "EN4  76T", "to": "JAS ON2"}],  // a parked car's plate, by its record id: JAS  ON2
  "upgrades": [{"key": "958e300a", "add": ["turbo", "transmission", "nitrous"]}],  // experimental parked-car upgrades
  "mods": [{"key": "958e300a", "set": {"bumper_f": "1d7ea12e", "livery": null}}],  // experimental: visible mods and liveries
  "untag": "all",                                       // experimental: clear the red tag flag on cars an editor added (or a list of record ids)
  "untrack": ["958e300a"],                              // experimental: take the tracker out of parked cars, by record id
  "tracker": true,                                      // experimental: unlock tracker removal before Randy's Mamba mission
  "shared": [{"code": "SGV1-...", "spot": "3ce76600:1"},  // experimental: a car someone shared, into a free spot
             {"car": {...}, "replace": "958e300a", "plate": "NEW 123", "name": ["18da80ad", "f476ce8c"]}],  // or in a car's place
  "experimental": false,                                // true to give safehouses, impound lots and the like, or park in a safehouse's parking
  "autosave": true                                      // optional: this file is the Autosave, so keep it within the size limit
}
```

**Models.** `model` is the 8-digit model hash (joaat of the model name) of one of the 334 models in
`garagedata.MODELS` (the research catalogue). Each has a tag: `garage_seen` (172: its class, cars, SUVs, pickups, vans,
bikes, is seen parked in a game-written garage; `seen` says whether this very model was), `garage_unseen` (157:
aircraft, boats, military, emergency and police vehicles, trains, trailers and props, and off-road, truck, utility,
industrial and transport classes, never seen in a game-written garage, so they may not spawn) and `edition` (5: the
Ultimate Edition '72 Deviant, '70 Riata, '67 Transgressor and Kit Car and the Vintage Vice City '55 Stanier). Every
model is offered, as the owner chose; the tag and the catalogue's `reason` say what is known.

**Records.** `record` is `"donor"`, `"none"` or `"auto"` (the default). A donor is one vehicle record of the same model
that some save holds (53 models: 32 from the owner's saves, 13 from the 100% save, 8 from the mega save), kept in the
garage form the game writes when it parks a car: the header and the parts word stream as they were, one plate TLV
(the template's `SGARAGE `, which is never written: the record gets the add's `plate` or Save Garage's own `SAV  GAR`,
and a record that carries a `plate_text` part word shows that word's plate instead, so the word is taken out when the
add names a plate: see Plates), and
its CRC-32 worked out again. It is written to the Vehicles section under a new id, which becomes the row's
SaveKey. `"none"` writes SaveKey 0, as the game does for an edition car it hasn't delivered yet; the game makes the
record when the car first spawns. `"auto"` uses the donor unless it still carries upgrade words (17 donors: game-written
nitrous or upgrade words in the stream, listed in `upgrades`), and for an edition car means `"none"`. `"donor"` for a
model without one is refused (`no_donor`).

**Shared cars** (experimental, two cars tested on one PS5; [vehicle-share.md](vehicle-share.md)). A car in a parking
(`:ambient:`) spot was never listed by the phone's vehicle app on a PS5, so the page offers a garage spot first. Each
`shared` entry is a car from a vehicle share code (`"code"`) or file (`"car"`, as `/api/garage/import` returns it) with
a free `"spot"` or a car to `"replace"` (by record id, spot id or `guid:`; neither: the first free spot), and optionally
a `"plate"` the player writes (as for `plates`: its `plate_text` words go) and an app `"name"` (two 8-hex words of
`appNames`, `00000000` for none). It needs `"experimental": true` (`experimental_only`). It is refused with the codes
`/api/garage/import` lists and every add check (`spot_taken`, `no_free_spot`, `vehicle_limit`, `item_limit`, ...); it is
written the add path's way with fresh identities and read back exactly (`verify_failed` otherwise). Its log line is
`step: "shared"`, with `key`, `spot`, `property`, `plate`, `appName`, `words`, `rows`, `experimental: true`, `tested:
false`. The same import into the spot it took changes nothing.

**Standout vehicles** (pull request #92 by DKSus17, 1.51.0). An `add` with `"standout": "<preset hash>"` picks the
generated recipe for that model and preset (`engine/standoutdata.py`, 54 of them). It requires `"experimental": true`
and a specific indoor spot in a standard garage the save already owns, such as `"1d285cdb:0"` (`bad_spot` otherwise).
It always builds a record from the recipe's parts, so it cannot be combined with `"record": "none"`, `edition`,
`police`, `variant` or a custom trunk (`bad_request`). Like every car Save Garage adds, it goes in without a tracker
word or tracker row. The same model, saved preset, spec and ordered parts already in the spot make the add a no-op.
An unknown recipe gives `unknown_standout` (the police standouts, such as the Valiant Tempesta, are added with
`"police": true` and `"variant"` instead), and one that fails its checks gives `invalid_standout` before any edits in
the request are made. `GET /api/garage` lists them as `standouts`: `[{"model", "preset", "name", "bytes", "children",
"registered", "plate", "image", "look", "config"}]` (`image`: the photo's file name in `ui/art/standouts`, or
null). See [Standout vehicles](standout.md) for recipe sources and PS5 test results.

**Aircraft called with ScooterBrothers** (1.53.0, experimental; tested on a PS5 by a community tester). An `add` of an
aircraft (a plane or helicopter of the catalogue, or the P-996 LAZER: `callable` in `catalogue`) may carry
`"slotModel": "<8 hex>"`, a garage_seen road car (`slotCar` in `catalogue`; `slotDefault` is the Banshee, `c1e908d2`).
Only the inventory row's ItemId becomes the road car's; the `0x7e56d644` record linked by its SaveKey is the aircraft's
own build (its model hash at offset 20), as are its serial, SaveKey, preset, the rows under it and the compendium.
ScooterBrothers lists and delivers the car under the road car's name and spawns the aircraft from its record: on a PS5,
a P-996 LAZER in a Banshee's slot showed as "Banshee" and, called outside in an open area, a flyable P-996 LAZER came.
Don't open the garage door where it is parked: it clips and can explode. It needs `"experimental": true` (an aircraft
without it is refused `model_not_garageable`, as before), always takes the aircraft's record (`no_donor` when it has
none; `"record": "none"` is `bad_request`), and `bad_slot_model` refuses a `slotModel` that isn't a road car, or one on an add that isn't callable
or is an edition car, police look or standout. Unlike a plain add without a spot, it isn't skipped when the save has the
model already; the same add into the same spot changes nothing. `read()` shows the car as `modded`, with `slotModel` the
road car's label; its log line has `slotModel` (8 hex) and `experimental: true`.

Since 1.53.1 the same works for every plain vehicle the garage refuses as not garageable, not only aircraft: the tester
reported it working with all the helicopters, military vehicles and tanks. `callable` in `catalogue` is true for an
aircraft or a `garage_unseen` Military-class model (the Buzzard, Cargobob, Valkyrie, P-996 LAZER, Rhino Tank and
others) that has a record: the classes tested on a PS5. Boats, trailers, trucks and the other vehicles the garage
refuses stay out until someone tests them (a wheelchair called this way crashed a player's game, 7 Dec 2026).

**Armed builds** (1.54.0, experimental, not tested on a PS5). A call (an `add` with `slotModel`) may carry
`"armed": true`: the record is then the game's configuration of the model with the most weapon mounts (parts whose
models are its gun and rocket pods or turret), less the non-spawnable marker and the advanced and integrated tracker
words. The Buzzard's plain build has no pods; its armed build is its configuration 8 (both pod pairs, the turret mount
and the searchlight). `armed` in `catalogue` gives `{"config", "weapons"}` for the Buzzard, Valkyrie, Sea Sparrow, APC
and '92 Patriot, and null for the rest; the P-996 LAZER has no weapon part in any configuration, so it has none.
`no_armed_build` refuses it on another model, `bad_request` on an add without `slotModel`. The military tracker stays
in the record as in every call; `untrack` takes it out and keeps the weapon mounts. The log line has `armed: true`.

**Game configuration looks** (1.52.0, not tested on a PS5). The game's own configurations of a car that carry a part
the Mod shop can't fit, added exactly as a standout is (`"standout": "<key>"`, the same checks and errors): the '88
Comet's widebody configurations 5, 6 and 7 (`engine/garagelooks.py`, generated by `tools/gen_garagelooks.py` from the
game's vehicle data), whose wide fenders are a body kit part (slot `body_kit`) that no game-written save holds as a
bought mod. The key is Save Garage's own id, joaat(`"<model>_config_<n>"`); the row gets preset 0 and no rows go under
the car. They are listed in `standouts` with `"look": true` and `"config"` the game's configuration number (what the 3D
view shows); a standout has `"look": false` and `"config": null`.

**Plates** (built on NexusRisen's pull request #38 and HelloMoon-1's pull request #41). A plate is the record's tag-7
TLV, 8 bytes, which the game draws one position each; on a Leonida plate the state emblem covers positions 4 and 5. So
the game writes its plates as 3 characters, 2 blanks, 3 characters: `EN4  76T`, its vanity-style `ZR0  FKS`, its
placeholder `BOB  RU ` (40 of the 47 record/plate pairs in the owner's game-written saves; the other 7 are story and
special plates). A plate written here is laid out the same way: 1 to 3 of `A-Z` and `0-9` left of the emblem and 1
to 3 right of it, a short left half from position 1 with spaces at its end, a short right half ending at position 8
(the game drops a plate whose last position is blank, and its own plates such as the 1010 Cheetah's `10    10` lay a
short right half out that way; #161): `"NZT EST"` (or `"NZT  EST"`, as `read()` shows it, or `"NZTEST"`: without a
space the last 3 go right) is `NZT  EST`, `"AB CDE"` is `AB   CDE`, `"ABC DE"` is `ABC   DE`, `"2F 2F"` is `2F    2F`.
7 or 8 characters without a space are one block across the emblem, ending at position 8, as the game's own
`47936504` and the GTA+ Elegy's `VBFIGHTR` are: `"PARTYGRL"` is `PARTYGRL`, `"PARTYGR"` is ` PARTYGR` (also accepted
as `read()` shows it, with the leading space). Tested on a PS5 Pro (14.40.00.05, 6 Dec 2026, nichtlegacy): a Vitello's
`2F    2F` and a Comet S2's `PARTYGRL` (the emblem behind the T and the Y); a block of 7 isn't tested. Refused:
`plate_characters` (anything but `A-Z`, `0-9` and the spaces between the halves, lower case too), `plate_too_long`
(more than 3 on a side, or more than 8 without a space), `bad_plate` (nothing left of the emblem, such as `"ABC"`
alone, a space at the start or the end, a third group, the game's placeholder `BOB  RU` or its halves `BOB` and `RU`
in any layout, or not text). An add with a record may name its `plate`;
without one it gets Save Garage's own `SAV  GAR` (an add without a record has none: `bad_request`). **Plate word.** A
record's tag-1 word list can hold one of the game's 923 `plate_text` part words (slot `a622a940`, `engine/garageplates.py`,
taken from the game's item database), each standing for a fixed plate string (`8ef0e7d4` is `BN8  21X`). The game shows
that plate and writes it back over the tag-7 bytes, so a plate written to tag 7 alone is lost. PS5 Pro (system software
14.40.00.05), 6 Dec 2026: before the fix, cars whose record held a word (a Comet S2 `8ef0e7d4` "BN8  21X", a Brigade
`8cb3fb2d` "ID9  16C", a Bison 1800 `99bdf265` "CM3  14L") showed the word's plate and the game wrote it back over tag 7,
while 8 cars without one kept the custom plate. With the word dropped, a parked Comet S2 showed GT3 RSS when called with
the phone and the game's own re-save kept `GT3  RSS` with no plate word; a Comet S2 configuration look added with a plate
(word dropped) and a car carried over with a plate kept theirs too. 20 of the 56 donor records carry a word (the Banshee
`e725da1f`, for one), and so do the '88 Comet widebody looks (`8cb3fb2d`). Whenever a plate you chose is written (an
in-place `plates` edit, or an `add` or `replace` with a `plate`: donor, stock, standout, configuration-look and police
builds), the record's plate words are taken out and its lengths and CRC-32 worked out again; an `add` without a `plate`
keeps the build's word, and a record whose plate isn't set is left as it is. The log entries carry `plateWordDropped`
(the word as 8 hex, or `null`), and `read()` gives each car's `plateWord`. The log's `plate`,
`to` and `from` are plates as `read()` shows them. `plates` changes the plate of a car the save has, named by its record id (`key`) with
the plate `read()` gave (`from`, `""` for the placeholder): only the 8 plate bytes and the record's CRC-32 change. Only
a car parked in a garage spot is changed (`read_only` otherwise). A record in the garage form (the plate TLV alone)
holding a real plate keeps the car's plate from save to save (PS5-tested). Since 1.51.0 a garage-form record holding
the placeholder `BOB  RU`, and a street record (which the game may swap for the placeholder from one save to the next),
can be changed too, the same way; not tested on a PS5 yet. Edition,
personal and impounded cars and the story cars of a safehouse's parking are left alone. A key no car has, or another
plate than `from`, is `stale_item`; a car whose record holds the new plate already is skipped. Tested on a PS5 after
title update 930.087.001: a parked car shows its new plate in the game, a short left half too (`AB   CDE`).

**Spots.** A spot id is `"<property>:<n>"` for a property's garage (spot `n` from 0) or `"<property>:ambient:<n>"` for a
story safehouse's parking, as `read()` lists them; `"<property>"` alone takes its first free spot. A `garage_0N` has N
spots. A spot is taken when a car under that garage uses it, or an edition car names that property and spot. Without
`spot` the first free spot of the garages the save owns (or gets in the same edit) is used: garages first, then a story
safehouse's own garage, then edition garages, `garage_02` from spot 1 as the game parks; parking spots only with
`experimental`, and impound lots never (`bad_spot`). The car's row goes in Lucia's vehicles list under the `garage_0N`
row, with its trunk (`vehicle_trunk_storage_<n>`) when every game-written row of the model has that size and the five
base wear rows for a four-wheeled road car; ParkingSpots, Properties, a serial of its own (never a configuration hash),
VehicleBitSets 32 with a record and 0 without, and the rest as the game writes a parked car. No registration row (the
game writes one only under edition cars), and a record built from a stock list gets a number in its bytes 24-25 as
every record the game wrote has. 1.42.2 to 1.44.1 wrote VehicleBitSets 48, the build's configuration as the serial, a
record numbered 0 and a registration row, none of which the game writes for a car it bought, registered or gave in the
story (see Red tag).

**Red tag (experimental, not tested on a PS5 yet).** `untag` clears bit `0x10` of VehicleBitSets, and nothing else, on
cars an editor added: a non-edition car with a record, parked in a garage spot, with a registration row under it or a
record numbered 0 (shapes no game-written car has). `"all"` takes every such car; a list names cars by record id
(`stale_item`: no car has it; `read_only`: the car has the bit but isn't one of those, such as a car the game itself
marked; a car without the bit is skipped). The game sets the bit on its own cars only on two of the owner's, never on a
car it sold or registered, and the one that kept it never had a mod bought: the likeliest cause of the red tag that
stops an added car being customised, but not proven (engine/garage.py RED TAG has the evidence). `read()` gives each
vehicle `tagged`, `untagEdit` and `untagWhy` (`game`, `edition`, `no_record` or `not_parked`), and `untag`:
`{"count", "experimental", "tested"}`.

**Trackers (tested on PS5).** A car's tracker is a word in its record's parts,
`advanced_tracker` (`bcd8a25f`) or `integrated_tracker` (`3a402c7e`, the "standard tracker"), and on some cars one row
under it, `vehiclemod_advanced_tracker` (`2650b00f`) or `vehiclemod_integrated_tracker` (`24532939`) at
`slotid_vmod_<model>_base_tracker`; a mod shop can refuse a car with one. Taking both out made a mod shop accept the
car, tested on a PS5 by someasshole. Since 1.50.0 an `add` or `replace` writes neither: up to 1.49.0, 12 donor records,
26 stock builds (the V-STR among them) and the police '19 Buffalo carried a tracker word, and the police Tempesta a
tracker row. Everything else is written as before (`engine/garage.py` TRACKERS). `untrack` takes the tracker out of
cars already in the save, named by record id: the tracker words of the record (its lengths and CRC-32 worked out
again, every other byte as it was) and the tracker row under the car, nothing else, checked and read back. Only a car
parked in a garage spot with a record of its own: `stale_item` (no car has that record id), `record_shared` (two rows
have it), `read_only` (a car it can't take the tracker out of); a car without one is skipped. `untrack` runs after
`remove` and `replace` and before the other edits. `read()` gives each vehicle `trackerKind` (`advanced`, `integrated`
or `null`), `trackerEdit` and `trackerWhy` (`not_parked`, `no_record`, `shared` or `layout`). A car the game builds
for the first time may still get a tracker of its own (someasshole's finding); order it once in the game, save, and
take it out then. Tested on a PS5 (5 Dec 2026): a Toros, a V-STR and a police '19 Buffalo added on a save from before
Randy's Mamba mission each went into a mod shop with no tracker message; `untrack` on a Toros 1.49.0 added with its
tracker (refused by a mod shop the day before), and on a police '19 Buffalo and police Tempesta, let each of them in.

**Police look (tested on PS5).** `"police": true` on an add builds the car with a patrol car's part list, markings and light bar included, under the model's normal spec, item and
configuration: Neon Tide's method (GPL-3.0-or-later, `engine/garagepolice.py`), which it reports delivered, fuelled and
modded on a PS5. Offered for the Tempesta and the '19 Buffalo (`policeLook` in the catalogue, with `policeRows` and
`policeBytes` for the page's estimate; `no_police_build` for any other model); a police Tempesta also gets the rows a game-made Tempesta has under it. Tested on the owner's PS5 for both models
(1.48.0): they arrive with the police look and can be fuelled, so `experimental` isn't needed. Up to 1.49.0 the
'19 Buffalo carried the patrol car's integrated tracker word (a player's showed a tracker no mod shop would take) and
the Tempesta a tracker row; since 1.50.0 neither is written (Trackers above). A `replace`
takes `"police": true` too (1.49.0; 1.48.0's page dropped it there and wrote the plain car). A row the game wrote under a police spec item (`vehiclespec_<model>_police_spec_item`, such as `4e72e665`, the
police Gauntlet Hellfire) is named `<model> (police)` by `read()`, with `policeOf`.

**Police variants.** `"variant": "<key>"` with `"police": true` adds one of the game's own police or
emergency cars (`engine/garagepolicevariants.py`, generated by `tools/gen_policevariants.py`): the three of its Law &
Order set, from research data by someasshole, keyed by their preset hash: the Enforcer Coquette (`98f65a5e`, preset
`a5088879`), the Valiant Tempesta (`1044926f`, `1f500350`) and the Alpha Bison (`17b17bf8`, `2f56bea2`); and since
1.50.0 21 more of the game's police and emergency configurations, read from the game's own vehicle data, keyed by
Save Garage's own id `joaat("<model>_emergency_config_<n>")` (for example the '19 Buffalo slicktop, configuration 7:
`{"model": "36f2d2cf", "police": true, "variant": "28a11052"}`). It is built the police look's way: the model's normal
spec, item and class, the variant's parts with the marker and tracker words left out, no tracker row, `V_PRESET` 0.
Since 1.51.0 (the owner's decision) without `"experimental"`, as is every police and emergency look, and a police add
of a `garage_unseen` model (the Ambulance, the Pumper, the '99 Stockade) isn't refused `model_not_garageable`; the
`tested` and `ps5` fields still say which a PS5 has shown, and no tracker is ever written. `no_police_variant` for a key that isn't one of the model's
variants; `bad_request` without `"police": true`. A `replace` takes `variant` too. The catalogue gives each model
`policeVariants`: `[{"id", "label", "ps5", "experimental", "rows", "bytes", "stripped", "roofBar", "slicktop", "kind",
"config", "standout"}]` (`ps5`: `"savegarage"` when Save Garage's own add was tested on a PS5, delivered and working:
the Enforcer Coquette, the Valiant Tempesta and the '19 Buffalo slicktop, configuration 7; else null; `slicktop`: a police car with no roof light bar part; `kind`: `police`, `ambulance` or `fire`; `config`: the
game's configuration number; `standout`: one of the Law & Order set). `read()` gives each vehicle `policeVariant` (its
key) and `policeVariantLabel` when its record holds 80% of a variant's own parts (of two, the one with more of them),
and marks it `policeLook`. Tested on a PS5 in Save Garage's form for the three with `ps5` set; the others not yet (the
Enforcer Coquette was also tested by someasshole, built TwistIt's way).

**Police & emergency section (1.51.0).** `GET /api/garage` gives `policeLooks`, every look the Garage adds with
`"police": true` (`garage.police_looks()`): `[{"id", "model", "variant", "label", "modelLabel", "modelName", "config",
"configExact", "configShare", "kind", "group", "slicktop", "roofBar", "tested", "experimental", "standout"}]`. `variant`
is null for the two police looks (the Police Tempesta and Police '19 Buffalo), whose `config` is the closest game
configuration by shared parts (`configExact` false). `group`: `police`, `sheriff_highway` (none yet: the game's data
names no department), `slicktop`, `fire_ems` or `other`. `tested`: tested on a PS5 (the two police looks, the Enforcer
Coquette, the Valiant Tempesta and the '19 Buffalo slicktop, configuration 7). `experimental`: false for every
look since 1.51.0. The page's cards send exactly the adds above; nothing new is written or refused.

**Tracker removal (experimental, tested on PS5).** `"tracker": true` writes the values Randy's optional mission
"¡Dale Mamba!" (task `e3d0f7e5`) writes when it unlocks the removal of advanced trackers, so a mod shop customises a car
with one (a car Save Garage added among them) before that mission: unlock `74113c00` set to 15 and `143011d4` given the
bit 2 in section `6df5d2cf`, the bit `0x40` of the showroomcontact entry `7915dfdf` in ScriptAmbientObjective, and the
ScriptContentPersistent bools `1b81b212` and `247feca8` true (appended at the end of the list where missing). Values
already in place are left alone, and nothing is written when the save records the mission. `tracker_too_early`: the save
has no showroomcontact entry yet; `tracker_layout`: a list isn't as the game writes it. PS5-tested on a Chapter 3 save
(4 Dec 2026): a car Save Garage added could be modded at a mod shop. Whether Randy offers the mission afterwards isn't
known. `read()` gives `tracker`: `{"state": "available" | "unlocked" | "done" | "too_early" | "layout", "missing",
"experimental", "tested", "task"}`. A copy to another save carries it only where that save's state is `available`.

**Edition cars.** `"edition": true` (models `fe6d9e0b` Dominator Buggy, `0bba2261` Elegy, `2bd3b846` '55 Stanier) adds
the Ultimate Edition Dominator Buggy, the GTA+ Elegy or the Vintage Vice City '55 Stanier the way the game writes them: in
`vehicle_storage_exclusive` at the car's own slot, pointing at spot 0 of its edition garage, with its kit, registration
and trunk. Without a record it is the car before delivery, exactly as the game writes it (SaveKey 0); with the donor
record it is the delivered car, and its edition garage is given with it when the save lacks it. A save that has the car
is left alone. `spot` isn't taken (`bad_spot`), and a model without an edition car is refused (`no_edition_car`).

**Properties.** `give` lists property ids from `read()`. Each gets its rows exactly as every save that has it writes
them (the property, its containers and their `garage_0N`, consecutive GUIDs), its unlock-list state the one the game gives
it while owned, `propertiesowned` + 1 when the game counts it, and, for a garage Vice City Real Estate sells, the
checking-ledger entry the game writes for a purchase (`Vice City Real Estate`, owner Lucia, the next EntryId, the
running balance) with the amount 0, since nothing is paid; the oldest entry goes when the list holds 100, as the game
keeps it. `"ledger": false` leaves the entry out, as the game does for the garages the story gives. 39 properties, by
`kind`: `garage` 17 (12 seen in game-written saves, 5 only in the mega save, `layout: "mega"`; 82398b06, 72254fb4 and
the stockyard are the ones the story gives in playthrough A), `edition` 3 (GTA+ `a5e222d4`, Ultimate Edition
`3a65e599`, Vintage Vice City `6b73f22b`), and, only with `"experimental": true` (`experimental_only` otherwise):
`safehouse` 5 (the story safehouses, which the story never lets coexist), `story` 1 (`398a64a7`, no garage), `impound` 11
(every save has them) and `unavailable` 2 (garages no save shows on sale). Properties the save owns are skipped.

**Mods and liveries (1.51.0, experimental, not tested on a PS5 yet).** `mods` changes the visible parts of a car parked
in a garage spot, by its record id: `[{"key": "<record id>", "set": {"<slot>": "<part hex>" | null}}]`, the slot named
by its suffix (`bumper_f`, `spoiler`, `livery` ...) or its hash; `null` is the model's stock (an empty slot), refused
`mod_no_stock` on a slot every configuration of the model fills. An add takes `"mods": {...}` too, with a record. What
is written is what game-written saves show a mod-shop purchase writing: the part's word (`joaat(part name)`) in the
car's record, one per slot, replacing the slot's old word, and the shop's item (`joaat("vehiclemod_" + part name)`) in
a row under the car at `slotid_vmod_<model>_base_<slot>`; a part with no shop item (most police liveries) is a word
only. Stats (nummods, spendvehiclemods) are left alone. The slots and parts come from the game's own data
(`engine/garagemods.py`, generated by `tools/gen_garagemods.py`); tracker words and items are never written. Only with
`"experimental": true` (`experimental_only`). Refused: `mod_unknown_slot`, `mod_slot_twice`, `mod_unknown_part`,
`mod_wrong_slot`, `mod_tracker`, `mod_no_stock`, `mod_slot_locked`, `mod_no_record`, and `stale_item`, `read_only`,
`record_shared` as for `untrack`. `read()` gives each vehicle `modEdit`, `modWhy` (`not_parked`, `no_record`, `shared`,
`street_record`, `layout`, `no_slots`) and `mods`: `{"words": [hex], "slots": {"<slot>": {"part", "item", "locked"}}}`,
and at the top `mods`: `{"experimental", "tested", "note", "newNote", "slots": [{"slot", "hash", "label", "new"}],
"models": {"<model>": [{"slot", "hash", "label", "stock", "options", "nullable", "new", "model3d"}]}, "names": {"<part
hex>": "<the game's name>"}, "groups": {"<rim hex>": "<wheel type>"}, "addModels": [hex]}` for the save's own cars.
`GET /api/garage/mods?model=<hex>[,<hex>...]` gives the same slot lists (with `names` and `groups`) for other models
(static data, no save). The page's 3D editor (the Garage's 3D editor tab) shows them on the car from the Save Garage 3D
assets.

**1.55.0 slots (experimental, not tested on a PS5 yet; `new: true`).** The same `mods` takes the shop's shared rims of
the model's wheel family (car or bike) in `rims`, and the slots `wheel_rim_size`, `plate_front_rear` (plate design),
`plate_base` (frame), `plate_position`, the part finishes `respray_ext_bumper_f`, `respray_ext_bumper_r`,
`respray_ext_bonnet`, `respray_ext_mirrors`, `respray_ext_trim1`, `respray_ext_roof`, `respray_ext_spoiler_body`,
`respray_ext_bedliner`, `respray_eng_exh_tips`, `respray_int_stitching`, `respray_wheel_brake_caliper`,
`light_tint_front`, `exhaust_vfx`, `engine` (Engine Upgrade Stage 1 to 4 of the model's engine family, only where the
family is known), `transmission` (Levels 1 to 3) and `boost` (nitrous or KERS), each on the models whose own data or a
game-written save has it. Written as above: the word in the record and the shop's item in a row, the shape every
game-written save holds for these slots. Factory paint, paint finish, Pay'n'Spray paint and window tint are not offered:
the game writes their row without a word in the record, and where it keeps the colour isn't known (garage.py MODS,
1.55.0 SLOTS). `model3d: false` marks a slot with no 3D part of its own; `names` are display only.

**Parts from other cars (1.55.0, experimental, not tested on a PS5 yet).** `partSwaps` puts a part of another model
on a car parked in a garage spot: `[{"key": "<record id>", "set": {"<slot>": "<part hex>"}}]`, in the slots that hold
a model's own parts (bumpers, splitters, skirts, spoilers, diffuser, hood, intakes, exhaust, grille, bull bars, skid
plate, snorkel, wings, mirrors, roof parts, aerials, towing, truck bed, rims, livery; not the shop's shared slots). Only
with `"experimental": true`. It is written as `mods` writes a part (the word in place of the slot's old word, the old
row out, read back, a no-op when applied again), as a word alone with no shop row: another model's item names that
model's slot alone, so the part goes in as a configuration's part does. The shop's shared parts (shared rims, liveries,
aerials) are `mods`' (`mod_unknown_part` here). A slot named in both `mods` and `partSwaps` for one car is refused
`mod_slot_twice`; `null` (the stock) is a `mods` edit (`bad_request` here). Refused also: `partswap_unsupported` (the car's model has no such slot), `mod_tracker`,
`mod_unknown_part`, `mod_wrong_slot`, and what `mods` refuses. `read()` marks a slot holding another model's part with
`"other": true`. `GET /api/garage/partswap?model=<hex>[&donor=<hex>]` (static data) gives `{"experimental", "tested",
"note", "model", "slots": [{"slot", "label"}], "donors": [{"model", "label", "parts", "fits"}]}` and, with `donor`,
`"parts": [{"slot", "part", "name", "grade", "why"}]` and `"unsupported"`: each part graded `fits` (the model has the
slot and every bone the part is mounted on), `mayNotShow` (`why`: `mount_unknown` or `mount_missing`) or `unsupported`
(`no_slot`, refused). The mounts come from `engine/garagepartswap.py`, generated by `tools/gen_garagepartswap.py`.

**Upgrades (experimental, not tested on a PS5 yet).** `upgrades` adds `turbo`, `transmission` and/or `nitrous` to a car
parked in a garage spot whose record is in the garage form with a valid tag-1 word list, named by its record id (`key`).
Those three have the same inventory item and record word across every vehicle class in the game-written saves and
`garagedata.DONORS` (`slotid_vmod_<model>_base_induction` / `_transmission` / `_boost`, plus the matching 32-bit word
appended to the record's tag-1 word stream with updated length and CRC-32). Upgrades the record already carries are
skipped; a mod slot that already holds a different item is refused with `slot_in_use`.

**Not supported yet** (`not_supported_yet`): as `upgrades`, engine stages, brakes, suspension, armour, KERS and other
mods (engine stages, transmission levels and KERS are `mods` slots since 1.55.0, experimental), upgrades inside an
`add` entry, and a `trunk` other than the model's own size (`read()` gives `trunk` per model; `null` when no
game-written row shows it).

**Idempotent.** A property the save owns, an edition car it has, a car named without `spot` whose model it has, and a spot
that holds that model already are skipped, so the same edit applied again changes nothing; the same edit of the same
save always writes the same bytes. Whatever is added is checked after: the inventory must be the old one plus exactly
the planned rows (each list's columns, Items, ParentGuids), every other inventory and section as it was, the records'
checksums right.

**Budgets.** Items may grow up to `money.ITEM_MAX` as for guns and items (4,095 less the 300 kept free where money.py
has no `ITEM_MAX`): `item_limit`. At most 40 vehicles, as the phone lists (`vehicle_limit`): every vehicle row counts, impounded, stored
and undelivered edition cars too, so it can refuse with spots free. With no free garage spot left but a story
safehouse's parking free, an add without `"experimental": true` is `parking_only` (1.51.0; it was `no_free_spot`). app.py refuses every
Autosave edit whose memory.dat would pass `savedit.AUTOSAVE_MAX` (`autosave_too_big`); with `"autosave": true` the
engine checks the same limit itself.

Refused, with nothing written: `bad_request`, `bad_plate`, `plate_too_long`, `plate_characters` (a plate, as above),
`read_only` (a plate the save doesn't hold as above),
`stale_item` (a plate or upgrade edit whose car or old plate isn't in the save), `slot_in_use` (an upgrade slot that already holds another part), `unknown_model`, `unknown_property`, `experimental_only`,
`not_supported_yet`, `no_edition_car`, `no_donor`, `no_police_build`, `bad_slot_model` (Aircraft called with
ScooterBrothers above), `model_not_garageable` (a `garage_unseen` model,
added or as a replacement, without `"experimental": true`), `model_held_back` (a model Save Garage no longer adds at
all, even with `experimental`: the CR5013, `5e2e6cb6`, which crashed the game when called on a PS5), `no_parts_record` (a car that would go in without a record, which
spawns without wheels: a model no save or stock build has a record for, such as the Jugular, or `"record": "none"`,
without `"experimental": true`), `edition_not_delivered` (the GTA+ Elegy without `"experimental": true`: one added to
the GTA+ garage showed on the map but not in the garage, issue #85), `no_free_spot`, `spot_taken`, `bad_spot`, `not_owned` (a spot of a
property the save doesn't own or get), `garage_layout` (the inventory isn't shaped as the game writes it, or an owned
property's rows don't match its layout), `inventory_damaged` (a Guid used twice, Items not listing every row once, a
dangling parent index, a ParentGuids entry without a child), `item_limit`, `vehicle_limit`, `guid_overflow`,
`autosave_too_big`, `verify_failed`, and for `remove` `record_shared`, `remove_unsupported` and `vehicle_active` (the
car is a character's only personal vehicle in `ScriptVehicleTracking`: switch cars in the game first). In a job's error
they carry the `save_` prefix.

`garage.read(b)` (`GET /api/garage`) gives what the Garage section needs: `vehicles` (each with `model`, `label`, `where`:
`garage`, `exclusive` (an edition car), `impound` (in an impound lot, or marked impounded) or `storage` (a personal or
phone-list car outside), `storage` (`personal`, `pool`, `other` or `null`), `guid` (the vehicle row's 16-hex GUID;
`remove` accepts `"guid:<16 hex>"` to remove non-garage, phone-list or record-free vehicles; where `ScriptVehicleTracking`
names the car, its entries go the way the game empties them: out of the personal-vehicle, impound and world-position
lists, -1 in the last-driven list, all zero in a one-entry list), `tracked` (whether `ScriptVehicleTracking` currently references its serial), `owner` (`jason`,
`lucia` or `null`), `modded` (true when its `0x7e56d644` record holds a different model hash than its inventory slot),
`slotModel` (the inventory slot's model label when `modded`), `heldBack` (why, for a car of a model Save Garage no
longer adds, the CR5013; else `null`), `policeLook` (true for a police look, the Police Tempesta or Police '19 Buffalo:
its record names the model's own spec with the patrol car's police parts), `trackerKind`, `trackerEdit` and
`trackerWhy` (its tracker, see Trackers), `property`, `spot`, `spotId`: the spot it stands in as
`spots` names it, or `null`, `record`, `key`, `plate`, `plateEdit`, `plateWhy`, `upgradeEdit`, `upgradeWhy`, and
`upgrades`: `{"installed": [...], "canAdd": [...], "blocked": [...]}` when editable), `spots`
(`id`, `property`, `label`, `garage`, `ambient`, `index`, `free`, `experimental`) and `freeSpots`,
`properties` (all 39: `id`, `kind`, `label`, `name`, `owned`, `layoutOk`, `experimental`, `layout`, `garages`, `catalog`
(the unlock state), `counted`, `sold`, `storyGiven`), `catalogue` (all 334: `model`, `name`, `label`, `class`, `tag`,
`seen`, `trunk`, `edition`, `reason`, `owned` (less the held-back CR5013), `donor` with `source`, `words`, `bytes`, `upgrades` and `note`,
`noRecord` (added on its own it would have no record, so only with `experimental`), `editionCar`, `callable` (an
aircraft or other not-garageable vehicle with a record) and `slotCar` (Aircraft called with ScooterBrothers above)), `slotDefault`, `editionCars`
(each with `experimental`: added only with `experimental`, the GTA+ Elegy; and `garageOnly`: its one-spot edition
garage holds only that car, the Dominator Buggy and the '55 Stanier), `tracker` (Tracker removal above), `propertiesOwned` (`value`, the game's `rule` and whether they agree), `items`, `itemsFree`,
`itemLimit`, `itemReserve`, `itemMax`, `maxVehicles`, `size`, `autosaveMax`, `upgrades` and `trunks` (`supported` and
`why`), `tags` and `problem` (a refusal code when the save can't be edited).

## Xbox saves (experimental, not tested on an Xbox yet)

engine/xboxsave.py reads and writes GTA VI's own save container, so a story save in the Xbox Series format can be
edited like a PS5 one. Nothing of it has been tried on an Xbox: every response says `"experimental": true` and
`"tested": false`, and the page should say "Not tested yet" wherever it offers it. Story saves only (`SARC0000` to
`SARC0015`); the Player and SettingsProfileSettings files are refused.

**These endpoints don't copy a save to or from a retail Xbox Series console.** Microsoft's console has no file access,
no USB copy and no save export, and Dev Mode doesn't run retail games, so they are for files a player already has. The
one way back onto a console is the experimental Windows-only Xbox cloud transfer (pull request #120, "Windows Xbox
cloud branch" below), which works through the Xbox app's own sign-in on the PC; everywhere else an Xbox save goes one
way.

### The container

GTA VI writes every story save as an ASAV container, on PS5 and on Xbox alike. Save Garage decodes it with the key file:
the JSAV inside is what the editor changes, and it packs it back into the same container when the save is sent:

| Offset | What |
|---|---|
| 0x000 | `ASAV`, then the version: **1 on PS5, 2 on Xbox** |
| 0x008 | kind (1 a story save), 3, and the flags 0x180 (encrypted, with an integrity trailer) |
| 0x018 | 0x170 + the packed size, 0x170 + the JSAV's size |
| 0x020 | when the game saved (Unix seconds), then the title the load menu shows (UTF-16) |
| 0x128 | the slot: `SARC0000`… (`SARC0015` is the Autosave, `sdimg_sce_sdmemory/memory.dat` on PS5) |
| 0x150 | 0x10000 on the Autosave; the PS5's `SAVEDATA_LIST_PARAM`; the completion percentage (float); the slot's number |
| 0x160 | the header checksum (Jenkins one-at-a-time over signed bytes, seeded 0x4BF672ED, of the header with this field zeroed) |
| 0x168 | the container's end |
| 0x170 | AES-256-CTR of the PKCS#7-padded LZ4 block of the JSAV, then a 32-byte integrity trailer (HMAC-SHA256) |

A PS5 save and an Xbox save of the same progress have the same encrypted bytes: converting one into the other changes
the version, the checksum and the trailer, nothing else ("1 to 1"). On PS5 the Autosave file is a fixed 2 MiB with old
bytes after the container's end; an Xbox blob ends with the container. On Xbox the game keeps each slot in a
connected-storage container named after it, holding two blobs: **Save Game Data** (the container, version 2) and **Save
Game Header** (296 bytes made from it: a version, 6; the data's size and joaat; its time, list value, both sizes and
title; and a joaat chained over those). The whole layout is in engine/xboxsave.py.

### The key values

Decrypting, packing and the trailer need four values (the AES key, the counter's start and the trailer's two SHA-256
states) that are the same for every save. **Save Garage has none of them.** They are read, as text and never run, from a
copy of `gta6_save_tool.py` in alfizari's GTA-6-Save-decrypt (commit ea3b8f4, SHA-256
`c3d68ab1112b276d2bb91ceab80ad757e29e5216860b111b9e23ed3574605be4`; it has no licence, so Save Garage doesn't ship it)
or from the JSON Save Garage keeps them in, and they must match `xboxsave.KEYS_FINGERPRINT`, a SHA-256 of them that can't
be turned back into them. They are kept as `xbox/keys.json` in the data folder, mode 600. `inspect`, the header, its
checksum and the Save Game Header need no key.

### Endpoints

All of them answer this computer only (a client from elsewhere gets HTTP 403, whatever `SAVEGARAGE_ALLOW` says), need
no console and nothing to sign in to, and send nothing anywhere: the one download, the key file, happens only when the
user asks for it. Uploads are raw `application/octet-stream` bodies of 1 byte to 32 MiB (the key file at most 256 KiB),
as for the local files of pull request #34. Errors are HTTP 409 `{"error": "<code>", "detail": "…"}`.

| Request | Body | Answer |
|---|---|---|
| `GET /api/xbox/status` | none | `{"experimental": true, "tested": false, "keys": false, "keysSource": "<the file's address>", "keysSourceSha256": "…", "maxBytes": 33554432, "imports": [{"id", "name", "slot", "title", "platform", "created"}]}`, newest import first |
| `POST /api/xbox/keys` | the key file (octet-stream) | Keeps its four values once they match the fingerprint (`xbox_keys_unknown` otherwise). Answers the status |
| `POST /api/xbox/keys` | `{"fetch": true}` | Downloads the key file from its published address (HTTPS through the proxy in use, at most 256 KiB) and keeps its values only when it is exactly that file. Only on the user's request |
| `POST /api/xbox/keys` | `{"forget": true}` | Removes the kept values |
| `POST /api/xbox/inspect` | any file | What it is, without the key and without keeping anything (below) |
| `POST /api/xbox/import` | an Xbox "Save Game Data" blob; a PS5 container or a GarlicSaves `chives.dat` is read the same way | Checks and decodes it, keeps the container and its JSAV under `xbox/imports/<id>/` in the data folder (the last 20 imports) and answers what `inspect` does, plus `id`, `created`, `source` (`asav` or `slayer`), and `ps5`: `{"subtitle", "listParam"}`, what a PS5 slot's `param.sfo` would show for it (`SUBTITLE`, and `SAVEDATA_LIST_PARAM` as `listParam` gives it) |
| `GET /api/xbox/jsav?id=…` | none | The import's JSAV, as `application/octet-stream`, named like the local files (`SARC0003`, or `memory.dat` for the Autosave) |
| `POST /api/xbox/export?id=…` | none, or the edited JSAV (octet-stream) | The import as an Xbox save: as it came when there is no body or the JSAV is unchanged (a PS5 container converted 1 to 1), else the edited JSAV packed into a new container that keeps the import's title, slot, time and percentage. Answers a zip (below) |
| `POST /api/xbox/export?slot=…` | none | A slot of the PS5 download (`sdimg_SAVEDATASARC0001`, `sdimg_sce_sdmemory`) as an Xbox save: unedited, the game's own container from the slot's `chives.dat`, converted 1 to 1 and checked against the decrypted copy; once Save Garage edited it, the edited save packed into a new container with the slot's header. Refused with `busy` while a task runs. Answers a zip |

`inspect` (and `import`) describe a file as:

```jsonc
{
  "format": "asav",               // asav (a container), slayer (a GarlicSaves chives.dat holding one), jsav (already
                                  // decoded: open it as a local file), save-game-header (the 296-byte blob), unknown
  "platform": "xbox",             // or ps5 (version 1)
  "version": 2, "kind": 1, "slot": "SARC0003", "name": "SARC0003",   // name: memory.dat for the Autosave
  "title": "Mission name", "time": 1795000000, "autosave": false, "percent": 32.67,
  "listParam": "30a41c00",        // the 4 bytes at 0x154 as the file stores them, the PS5's SAVEDATA_LIST_PARAM
  "encrypted": true, "checksumOk": true, "story": true, "packedSize": 403233, "size": 1306752, "fileSize": 403440,
  "supported": true, "why": null  // why: the refusal code when supported is false
}
```

An export is `application/zip`, named `SARC0003-xbox.zip`: `SARC0003/Save Game Data`, `SARC0003/Save Game Header` and
a `README.txt` saying what they are and that they are not tested on an Xbox. Every container written is decoded again
and must give back the JSAV it was made from; a container converted 1 to 1 keeps the game's own encrypted bytes.

Error codes: `xbox_bad_upload` (not octet-stream, empty or too big), `xbox_not_a_save`, `xbox_already_decoded` (a
JSAV: open it as a local file), `xbox_header_blob_only` (the Save Game Header blob, not the save), `xbox_not_story` (a
Player or settings file), `xbox_unknown_version`, `xbox_unknown_flags` (a container the game doesn't write for a story
save), `xbox_bad_header`, `xbox_bad_checksum`, `xbox_truncated`, `xbox_bad_tag` (the integrity trailer doesn't match:
damaged, or not written by the game), `xbox_bad_padding`, `xbox_bad_lz4`, `xbox_size_mismatch`, `xbox_not_jsav`,
`xbox_bad_jsav`, `xbox_too_big`, `xbox_container_mismatch` (a slot's `chives.dat` doesn't hold the save decrypted next to
it), `xbox_no_container` (GarlicSaves sent no `chives.dat` with the slot), `xbox_no_import`, `xbox_keys_missing`,
`xbox_keys_unknown`, `xbox_keys_download`, `xbox_verify_failed`, and `no_slot`, `busy` and `bad_request` as elsewhere.

### With the local files of pull request #34

The page no longer calls these endpoints itself: Open a save file goes through `/api/platform/` (below), which opens
an Xbox save, and a save from VIctory or Whiplash, in the same local-file editor as a decrypted PS5 save and writes it
back for each platform. `/api/xbox/` stays for tools and tests. An edited save goes to a PS5 slot through
`/api/recover-slot`, as every local file does; the PS5 slot keeps its own mission title.

## Saves from other platforms (experimental, not tested there yet)

engine/platforms.py finds the story saves in what a player has from an Xbox Series, VIctory or Whiplash, opens one in the
editor as a file on this computer (the local files of pull request #34, `localEdit`), and writes the edited save back
the way each platform takes it. VIctory and Whiplash are PC ports of the Xbox Series build and keep its save format;
Save Garage reads and writes only the saves themselves and never touches a game's folders: every result is a new file
the player puts in place. None of it has been tried on an Xbox, VIctory or Whiplash yet, nor a save from one of them on
a PS5: every answer says `"experimental": true` and `"tested": false`, and the page shows "Experimental, not tested yet".
Story saves only (`SARC0000` to `SARC0015`).

**An edited save goes back onto a retail Xbox Series console only through the experimental Windows-only Xbox cloud
transfer** (pull request #120, "Windows Xbox cloud branch" below; the page says so, on Windows with how to choose it,
elsewhere that it needs Save Garage on Windows). Xbox cloud storage refuses uploads from other apps (HTTP 403 for every
token a community tool can get), there is no USB copy or save export on the console, and Dev Mode doesn't run retail
games. Without it, it is one way: a player
downloads their own cloud save, read-only, with a tool such as
[xbox-cloud-save-downloader](https://github.com/ardax12/xbox-cloud-save-downloader) (MIT), which signs in on
Microsoft's own page. Save Garage links to it and never bundles, runs or automates it, never signs in to Microsoft and
never handles Microsoft credentials. The downloaded save then opens here and goes to a PS5 (below), to VIctory or
Whiplash, or comes back out as Xbox files for PC builds.

### What goes in

`POST /api/platform/inspect?name=<file or folder name>` takes one upload as `application/octet-stream`, 1 byte to
64 MiB (`maxUpload`): a single file, or a zip. The page makes a folder the player chooses into one zip first (stored,
UTF-8 names), with only the files a save is made of: a slot's blobs and manifest, everything under `saves/` and
`storage/`, PS5 save files, and an Xbox download's blobs and `wgs/` files. What it recognises (`kind`):

| `kind` | What | `platform` |
|---|---|---|
| `jsav` | a decrypted PS5 save (`memory.dat`, `SARC0001`, with an optional extension) | `ps5` |
| `asav` | one save container: PS5 (version 1), or the Xbox format (version 2: an Xbox "Save Game Data" blob, or a VIctory or Whiplash slot's file `0`) | `ps5` for version 1; else `xbox` for a file named Save Game Data, `victory` for a slot's `0`, or what the name says (`xbox` when it says nothing) |
| `slayer` | a GarlicSaves `chives.dat` holding a PS5 container | `ps5` |
| `xbox-zip` | an Xbox cloud save download: `SARCnnnn/Save Game Data` (with its `Save Game Header`), as Save Garage writes it and as the downloaders' `reconstructed/` folder has it, or their `wgs/` folder (`containers.index` version 14, `container.N`, blobs named by GUID) | `xbox` |
| `profile` | a VIctory profile zip: F1 > EXPORT SAVE's zip of `saves/` and `storage/`, or a "backup before import" zip; `saves/` or `storage/` may have folders around them, or the zip may start at the player's, the title's or a container's folder, as VIctory's import takes them | `victory` |
| `backup` | a title-folder backup: the game's `7952987A/` folder with `saves/` and `storage/` | `whiplash` |
| `ps5-zip` | a PS5 save folder zipped (`sdimg_SAVEDATASARCnnnn/SARCnnnn`, `sdimg_sce_sdmemory/memory.dat`, with `chives.dat` and `param.sfo`) | `ps5` |
| `files` | a zip of loose save files of the kinds above | from their versions |

The answer is kept (the newest 12 uploads, in the data folder's `platform/uploads/`) for open and export:

```jsonc
{
  "id": "<24 hex digits>", "fileName": "GTA VI saves export.zip", "created": 1795000000, "size": 2531840,
  "kind": "profile", "platform": "victory",          // where it most likely comes from
  "platforms": ["victory", "whiplash", "xbox"],       // where it could come from: the page lets the player say
  "profile": {"player": true, "settings": false, "storage": true, "containers": 4, "wrapper": "", "skipped": 0},   // profile and backup only
  "supported": true, "why": null,                     // why: a refusal code when no save can be opened
  "experimental": true, "tested": false,
  "saves": [{"id": 0, "slot": "SARC0001", "name": "SARC0001", "title": "Hidden Charges", "time": 1795000000,
             "percent": 61.38, "autosave": false, "version": 2, "encrypted": true, "supported": true, "why": null,
             "folder": "SARC0001~…", "path": "…"}]    // folder: in a profile; path: in a zip of files
}
```

`inspect` needs no key values. An encrypted save (`encrypted: true`) opens only once the key file is set up
(`/api/xbox/keys`, in "Xbox saves" above); the page offers the opt-in download and loading the file by hand.

`POST /api/platform/open` with `{"id", "save": <the save's id>, "platform"?}` decodes that save, checks it, and opens it
as a file on this computer (the state's `localEdit` is true, `slots` holds just it), then answers the state.
`platform` is where the player says it comes from, one of the upload's `platforms`: the file alone can't tell an Xbox,
VIctory or Whiplash save apart. Refused with `busy` while a task runs or another file is open on its own.

While it is open, `state.platform` says where it came from:

```jsonc
{
  "source": "victory", "platforms": ["victory", "whiplash", "xbox"], "kind": "profile",
  "slot": "SARC0001", "name": "SARC0001", "title": "Hidden Charges", "fileName": "GTA VI saves export.zip",
  "container": true,          // the game's own container is kept, so an unchanged save goes back 1 to 1
  "base": {"kind": "profile", "profile": {…}, "saves": [{"slot", "name", "title", "percent", "supported"}]},   // or null
  "experimental": true, "tested": false
}
```

It is kept with the file (its `platform/` folder in the data folder's `decrypted-edits/<id>/`), so a save edited this
way opens again from the list with its platform (`GET /api/local-library` gives each file's `platform`, or null). A
save of a PS5 download opened on its own (`/api/open-backup-slot`) has `state.platform` too, `kind` `download`, with
the game's container from the slot's `chives.dat`, so it can go to another platform 1 to 1.

### What comes out

`POST /api/platform/export` with:

- `target`: `xbox`, `victory`, `whiplash`, `ps5-file` or `ps5-container`;
- either `selectionId` (the file open on its own, as saved: unsaved edits are left out) or `file` (a save of the open PS5
  download, edited or not, e.g. `sdimg_SAVEDATASARC0001`);
- `slot`: the story slot it takes there (default: its own);
- `mode`: `xbox` `blobs`; `victory` `profile` (into the player's profile zip, with every other save kept), `alone`
  (this save only: VIctory's import then replaces all their saves) or `folder` (the slot's folder only); `whiplash`
  `backup` (the same title-folder backup with only this slot changed) or `folder`;
- `base`: the profile or backup to write into, `source` (the one the save came from: the default), an upload's `id`
  (a profile or backup zip the player gave at export time), or `none`.

| Target, mode | The download | How it goes in |
|---|---|---|
| `xbox` | `SARC0003-xbox.zip`: `SARC0003/Save Game Data` (the container, version 2) and `SARC0003/Save Game Header` | For PC builds that read the Xbox files. It can't go onto a retail Xbox by itself; only the Windows Xbox cloud transfer sends saves back |
| `victory` `profile` | `Save Garage - SARC0003 for VIctory.zip`: the player's `saves/` with only that slot changed, the Player profile kept, without the settings containers and `storage/` (VIctory's own export leaves them out, and its import keeps the player's) | Put it in VIctory's Saves folder, where F1 > EXPORT SAVE puts its zips, then F1 > IMPORT SAVE, and restart the game: VIctory zips the old saves first ("backup before import …"), then replaces `saves/` whole |
| `victory` `alone` | the same zip with this one save | The same; every other save the player has on VIctory goes |
| `victory` or `whiplash` `folder` | `Save Garage - SARC0003 folder.zip`: `7952987A/saves/…/SARC0003~<hash>/v<N>/` with a version above any the player has (1000 when the profile isn't known) | With the game closed, copy `7952987A` into the game's data folder and let it merge; the game reads the newest version |
| `whiplash` `backup` | `Save Garage - SARC0003 for Whiplash.zip`: the same title-folder backup, settings and `storage/` too, with only that slot changed | With the game closed, rename the old `7952987A` folder (to `7952987A-before`), put this one in its place. Whiplash has no published import; a build with F1 > IMPORT SAVE takes the VIctory zip |
| `ps5-file` | the decrypted file (`SARC0003`, or `memory.dat` for the Autosave), ending with the zero bytes the game writes after its JSON | Into a PS5 download's save through `/api/recover-slot` (below). Not into a save mounted on a jailbroken PS5: the game reads the container there, not the decrypted file |
| `ps5-container` | the file as the PS5 keeps it inside its save image: the container, version 1, with the current time; `SARC0003`, or for the Autosave a `memory.dat` of exactly 2 MiB. Needs the key file. An Autosave over 2,080,000 bytes is `save_autosave_too_big` | On a jailbroken PS5 with the game closed, in Garlic Manager: mount the slot's save (`sdimg_SAVEDATASARC0003`, `sdimg_sce_sdmemory`), replace the file of that name, unmount |

Each zip has a `README - Save Garage.txt` saying the same, and that it is experimental. Every container is written for
its slot: an unchanged save in its own slot keeps the game's encrypted bytes (only the version, the header checksum and
the integrity trailer differ between PS5 and Xbox, "1 to 1"); an edited one is packed under the header it came with,
else the destination slot's header from the player's profile, else a header made for it (its title, now, and the 100%
figure the checklist reads; the PS5's list value, which follows the mission, can't be worked out and is 0). For VIctory
and Whiplash (1.52.0) an edited save, or one moved to another slot, is dated now (never earlier than its own time plus
one second), so the game lists it as the newest save and Continue loads it; `summary.dated` says so and `summary.time`
gives the time it carries. Every zip
written is read back like an upload: the slot must decode to exactly the save, and every other entry must be unchanged.

The answer is kept (the newest 12, in `platform/exports/`):

```jsonc
{"id": "<24 hex digits>", "name": "Save Garage - SARC0003 for VIctory.zip", "size": 2502144, "target": "victory",
 "mode": "profile", "slot": "SARC0003", "from": "SARC0003", "source": "xbox", "created": 1795000000,
 "summary": {"how": "replaced", "version": 4, "others": ["SARC0001", "SARC0015"], "player": true, "withProfile": true,
             "title": "Hidden Charges", "header": "container", "unchanged": false, "time": 1795000000, "dated": true},
 "experimental": true, "tested": false}
```

`GET /api/platform/download?id=…` answers the file (`application/zip`, or `application/octet-stream` for `ps5-file` and `ps5-container`)
with `Content-Disposition: attachment` and the name in both forms (ASCII and RFC 5987).

`GET /api/platform/status` answers what `GET /api/xbox/status` does (whether the key file is set up, where it is
published, the imports), plus `maxUpload`, `platforms` (`ps5`, `xbox`, `victory`, `whiplash`) and `targets`.

All of them answer this computer only (HTTP 403 for any other client, whatever `SAVEGARAGE_ALLOW` says), need no PS5
and nothing to sign in to, and send nothing anywhere: the one download is the key file, and only when the player asks.

### To a PS5

A save from another platform reaches a PS5 the way any file on this computer does (pull request #34): with it open,
"Prepare to send to the PS5" closes it and keeps the edited file, the player opens a download of their PS5 and chooses
the save it replaces, and `POST /api/recover-slot` puts it in that save (Save Garage packs it with the key file; the
save keeps its own mission title on the PS5). Then the download goes back with Send back as usual, and
"Put the originals back" undoes it. The Autosave keeps its 2,080,000-byte limit. The page shows these steps, from the
Xbox cloud download to Send back, wherever the player is on the way.

A PS5 takes the `ps5-container` export too: copy it over the save with Garlic SaveMgr, or put it where the console's
save manager expects it. An unedited Xbox Series Autosave converted this way (the same ciphertext, version 1, the current time, filled to
2 MiB) was loaded in the game on two jailbroken PS5s (pull request #109): on 3 Dec 2026 a file made by a separate script
with the same steps (PPSA38500, system software 12.60), then this export itself (7.61, Garlic Manager v1.15-beta23),
played on, saved and loaded again. A manual slot, an edited save and a save moved to another slot haven't been loaded on
a console yet.

### Errors

HTTP 409 `{"error": "<code>", "detail": "…"}`: `platform_no_saves` (nothing Save Garage recognises), `platform_too_big`,
`platform_bad_zip` (a link, an encrypted entry, a name that could leave its folder, a device name, a duplicate),
`platform_bad_manifest`, `platform_missing_blob`, `platform_slot_mismatch` and `platform_header_mismatch` (a damaged
slot folder), `platform_not_xbox` and `platform_not_ps5` (a save of the other format among its files),
`platform_jsav_name` (a decrypted save whose name doesn't say which save it is), `platform_json_only` (save data as text),
`platform_not_a_profile` (a base that isn't a profile or backup), `platform_need_profile` (a VIctory profile import or a
Whiplash backup without the player's zip), `platform_bad_slot`, `platform_no_upload`, `platform_no_such_save`,
`platform_no_export`, `selection_changed`, `no_slot`, `busy`, `bad_request`, and the `xbox_*` codes of "Xbox saves" above
(`xbox_keys_missing` when an encrypted save needs the key file).

## The PS5 connection: Garlic SaveMgr

Save Garage's only PS5 connection is **[Garlic SaveMgr](https://github.com/earthonion/garlic-savemgr)**, a save manager
that runs on the console and serves its saves over HTTP on port 8082 (engine/garlicmgr.py). There is no sign-in, no
pairing, no Data Transfer and no key of our own.

| Endpoint of Garlic SaveMgr | Used for |
|---|---|
| `GET /api/status` | `consoleStatus`: whether it answers, and what is mounted |
| `GET /api/users` | the console's users (`state.users`) |
| `GET /api/saves` | the GTA VI saves it lists; `/api/download` reads only the ones of the chosen account |
| `GET /api/mount?idx=N` | mount one save before reading or writing it |
| `GET /api/download` | the mounted save's folder, as a zip, with the game's own container inside |
| `POST /api/upload_file?name=<file>` | write an edited container into the mounted save |
| `GET /api/unmount` | finalize the save and unmount it |

A save's container (ASAV, version 1 on a PS5) is decoded and encoded **here**, by engine/xboxsave.py with the key file;
the console's ZIP is only the transport. Download, patch and send back keep the layout described in
[Saves on this computer](#saves-on-this-computer): `orig/<image>` is the container as the console sent it,
`dec/<image>/` its decoded contents, `mod/` the saved edits and `enc/<image>` the container packed again for the send.

The console in use is remembered in `config.json` (`"garlicMgr": {"url": …, "host": …}`) and in `last_console.json`;
nothing about an account or a key is stored.

## Unsaved edits kept across a restart (1.53.0)

Each slot in `GET /api/state` carries `draftKey`: 32 hex characters, a hash of the slot's file name and the bytes its
edits are made against (`read_slot`). The page keeps each save's draft (its edits before **Save edits**) under that key,
so it never comes back for another save, or for a newer download or copy of the same save.

- `GET /api/drafts?keys=k1,k2` returns `{"drafts": {key: {"key", "file", "at", "count", "stunts", "draft"}}}` for the
  keys of saves open now that have a draft kept.
- `POST /api/drafts` with `{"key", "file", "count", "stunts", "draft"}` keeps one save's draft; `"draft": null` drops it.
  A key that isn't a save open now is refused with `bad_slot`; a draft over 1 MB with `draft_too_big`; a data folder that
  can't be written with `draft_not_kept`.

Drafts live in `<data>/drafts/<key>.json` (engine/drafts.py): at most 40 files and 16 MB, none older than 30 days. A key
in a draft that names a credential (token, password, secret, cookie, auth) is left out. The page also keeps a copy in
localStorage (`save-garage-drafts`, at most 12) and offers a kept draft back with Keep them or Discard; it drops one
once nothing in it is left unsaved, since the save holds what was saved.

## Saves on this computer

Every download stays on this computer, so it can be opened again, and a decrypted save file can be edited without the PS5
(pull request #34). These endpoints answer this computer only (loopback clients), even with `SAVEGARAGE_ALLOW` set, and
while a file is open on its own every other client is refused.

- `GET /api/local-history`, with a PS5 chosen: its downloads (`sessions`, the newest first), the ones sent back (`sent`)
  and `recoveries`, each `{"id": "<download>/<copy>", "date": "<download>", "created": <Unix time it was made>}`.
  `POST /api/open-history` with `{"session": "<download or recovery id>"}` opens one as the download to edit and send,
  whatever its age (the page warns first about an older one, or one sent back before), after checking its backup
  (`incomplete_backup`).
- `GET /api/offline-backups`, before a PS5 is chosen: every download on this computer, as `<console>/<date>`, together
  with `sent` and `recoveries` (`{"id": "<console>/<date>/<copy>", "date", "created"}`); with `?backup=<id>` (a
  download or recovery id), its decrypted story saves, `{"slots": {"SARC0001": "<mission title>", "memory.dat": "…"},
  "savedAt": {"SARC0001": "2026-11-20T16:27:05Z", "memory.dat": null}}` (each save's `savedAt`, see the state's `slots`).
  `POST /api/open-backup-slot` with `{"backup", "name"}` opens one of them on its own, with its `savedAt`.
- `POST /api/local-delete` with `{"kind": "edited" | "download" | "recovery", "id": "…"}` (this computer only) deletes
  a file edited on its own (its `id` from `/api/local-library`), a download with its backups and recovered copies
  (`<date>` with a PS5 chosen, `<console>/<date>` before), or one recovered copy (`<date>/<copy>` or
  `<console>/<date>/<copy>`), and answers `{"ok": true, "state": …}`. What was open from it is closed first. Only an
  entry the lists above offer is deleted, and only when its folder is inside Save Garage's data folder with no symlink
  or junction on the way. Refused, with nothing deleted: `bad_slot` (any other id), `busy` (while a job runs);
  `delete_failed` when the folder can't be removed (a file in use).
- `POST /api/local-open?name=SARC0001` (or `memory.dat`) with the decrypted file as `application/octet-stream`, up to
  32 MiB, opens a file on its own. Zero bytes after its JSON beyond the 2 to 17 the game writes (the GarlicSaves
  website pads its decrypts with thousands) are cut back to the game's own. `GET /api/local-library` lists the files saved that way
  (`{"files": [{"id", "name", "modified", "platform", "savedAt"}]}`, `platform` being where a save opened from another
  platform came from, or null, and `savedAt` when the PS5 wrote the save it was opened from, for one opened from a
  download on this computer, or null), and `POST /api/local-reopen` with `{"id"}` opens one again, with its platform.

While a file is open on its own, `localEdit` is true and `slots` holds just it. `/api/patch` (with the state's
`selectionId`) saves the edited file on this computer, without GarlicSaves (stage `local_saved`): it ends where its JSON
does, then has the zero bytes the game writes there, a zero byte and 1 to 16 more up to the next 16-byte boundary (pull
request #42). `/api/restore` drops the edit. `GET /api/local-file?selectionId=…` answers the file as saved (Export), and
`POST /api/local-close` with `{"selectionId"}` closes it and brings back what was open before. Anything else but the
preview, stunt edits, cancel, quit, the network check and the update controls is refused then with `selection_changed`.

A file goes back to a PS5 in a save of one of its downloads: with that download open,
`POST /api/recover-slot?file=<save>&source=<file name>&selectionId=…`, with the file as `application/octet-stream`,
starts a `recover` job (stages `recover_check`, `encrypting`, `importing`, `ready_to_upload`). The file must be a story
save that fits the save's image, with nothing after its JSON but zero bytes (any number: the game writes 2 to 17, the GarlicSaves website's decrypts
thousands), and
moving progress between the Autosave and a manual save needs `confirmTypeChange=1`. It goes in with the game's zero
bytes in place of its own (as a file saved on this computer has them), and the Autosave's 2,080,000-byte limit counts
them. The save keeps its own mission title on the PS5. The job copies
the download into a recovery copy in its `recoveries` folder, keeps the save's own file as `before-recovery` (Undo all
edits puts it back) and makes the copy the open download; its `recovery-source.json` says what it was made from and when
(`created`, Unix time). The three newest copies of each download are kept, by that time. A recovery cut short by closing
Save Garage leaves a `.recovery-*` working copy in the console's sessions folder, which the next recovery, or choosing the
PS5 while no job runs, takes out. After a restart, the recovery in use (`active-recovery.txt`) comes back as a download
does: within `RESTORE_HOURS` (6) of when it was made, not once its download was sent back, and not from a download used
again (pull request #33); otherwise the latest download decides.

In `state`: `selectionId` changes whenever what is open does (a download, a restore, a recovery, a file opened or
closed). `/api/patch`, `/api/restore` and `/api/recover-slot` carry it, and one that no longer matches is refused with
`selection_changed`. `draftSession` stays the same for a download across restarts, so the page keeps its unsaved edits.
`snapshot` is the open download's `date` (its folder name), whether it was `sent` back before and whether it is `older`
than the newest download. In a recovery copy, `recoveredFrom` is an opaque id of the session it was made from,
`recoveredSlot` the save that holds the file, and that slot's `recovered` is true. `backupReady` says whether the
originals still match the hashes taken at the download (`orig/hashes.json`; a download from before keeps the hashes of
its originals the first time) and the edited library its manifest: `null` while a job runs. Polls hash only files that
changed; `?verifyBackup=1` checks everything again. Sending back, Undo all edits (the originals only) and a recovery
check it first and end with `incomplete_backup` when it fails.

Errors: `invalid_recovery_file` (not a decrypted story save Save Garage can open, too large, or a crossing without
`confirmTypeChange`), `incomplete_backup`, `recovery_import_failed` (the save didn't check out once the file was in it;
nothing changed), `recovery_interrupted` (cancelled, or what was open changed, during the job), `selection_changed`,
and `bad_slot` (a save, download or saved file that isn't there).

## Updates

`state.update` is what engine/updater.py reports (README.md, "Updates", tells users the same):

- `auto`: the "Update automatically" setting (`autoUpdate` in `config.json` in the data folder, on unless it is
  `false`). While it is on, Save Garage checks `https://api.github.com/repos/NotHGM/save-garage/releases/latest` at
  start-up and every 6 hours; while it is off, only `POST /api/update/check` does, and nothing is downloaded or
  installed.
- `mode`: `install` for a release build the updater may update, `notify` for anything else, which only shows that a
  new version is out; then `why` says why: `checkout` (a `.git` in the app's folder or one above it), `not_desktop`
  (not started by the build's launcher), `read_only` (a folder it can't write to) or `unknown` (another layout, or a
  `build.json` that doesn't match the running version). `flavour` is `windows`, `macos` or `linux` from `build.json`.
- `status`: `idle` (no check yet), `checking`, `current` (up to date), `downloading` (`progress` bytes of `total`),
  `ready` (staged: installs at the next start or with `/api/update/restart`), `available` (a newer version that this
  copy doesn't install: notify mode, automatic updates off, or a version needing a new Python runtime, `error`
  `runtime`, not downloaded again), `failed` (`error` says why) or `check_failed` (GitHub couldn't be read; `error`
  `check_failed`).
- A desktop app's folder (`Save Garage.exe` and `app`, no `Start Save Garage.bat`) updates like the Windows zip, from
  the same file: only `app` is replaced, never the program. A release whose `build.json` has a `shellMin` newer than
  the running app (`SAVEGARAGE_SHELL`) is `available` with `error` `runtime`, like one that needs a new Python runtime.
- `current` is this version, `latest` the newest one found. `notes` is the GitHub release page of `latest` (or of this
  version), for the release notes and the downloads. `installed` is set in the first run of a version the updater
  just installed. `canRestart` is true while an update is staged and no task runs; `restarting` once it restarts.
- `phase` is `download` while the file comes in and `verify` while it is checked (checksum, archive, package), else
  null. `skip` is the skipped version (`skipVersion`), `chosen` the version the user chose to install with
  `/api/update/install` (installed by the restart even with automatic updates off). `action` is what the update prompt
  offers: `restart` (staged), `install` (download it now: `/api/update/install`), `download` (this copy can't install
  it: a `notify` mode, a new runtime needed, or a version the bootstrap gave up on; the release page) or null (nothing
  newer, or a check under way).

`GET /api/update/notes` answers the release notes of the newest version found in this run, `{"version": "1.49.0" | null,
"title": "...", "notes": "...", "cut": false, "url": "https://github.com/NotHGM/save-garage/releases/tag/v1.49.0"}`:
the release's name and text (markdown) from the same GitHub answer the check reads, as plain text with control and
text-direction characters taken out, up to 20,000 characters (`cut` when longer). They are shown, escaped, and never
used to decide anything; the signature covers what is installed, not the notes. The page renders a small part of
markdown (headings, paragraphs, lists, bold, code, https links, which open in the browser) and nothing of any HTML.

A newer version is installed only when `SHA256SUMS.txt.sig` is a valid Ed25519 signature of `SHA256SUMS.txt` by the
release key pinned in engine/updater.py, the build's file matches its SHA-256 there, every name in the list carries
that version, and the archive passes the unpacking checks. Otherwise `status` is `failed` with `error`: `unsigned`
(no signature or no list), `bad_signature`, `bad_version` (a list for another version, or a malformed one),
`no_asset` (no file for this build), `bad_checksum`, `too_large` (over 100 MB, or unpacking to more than 400 MB),
`bad_archive` (a link, device, absolute path, `..` or a file outside its `SaveGarage` folder), `bad_package` (not
this build, or files missing), `network` (the download didn't finish), `disk`, `install_failed` (cut short twice),
`start_failed` (the new version didn't answer `/api/state` within 90 s, or stopped before it did, so the old version
was put back) or `internal`. A version that didn't start or couldn't be installed (`start_failed`, `install_failed`)
is not tried again; the other failures are retried at the next check.

## Equip item by hash (experimental)

`GET /api/equip?file=<slot file>&who=jason|lucia&hash=0xD63D6549[&mode=equip|unequip&add=1&ack=1&kept=1]` returns `{item, preview?, refused?}`:
`item` is `equip.inspect` (name, slot, category, compatibility, ownership, worn state, conflicts, `verified`), `preview` the log lines applying the
change would produce, `refused` the engine's refusal code. Nothing is written. The change itself is the `equip` edit of the save job:
`{"equip": {"jason": {"equip": ["0xD63D6549"], "unequip": [], "addIfMissing": false, "acknowledgeUnverified": true}}}`.
Refusals include `kept_elsewhere` (the game keeps what is worn at that slot outside the outfit's kits in this save, as for Lucia's hat and
glasses), `same_slot` (two equips at one slot in one edit) and `hides_outfit` (a piece in `equip.HIDES`, which a PS5 showed hiding a whole
saved outfit, even acknowledged; Jason's sports gloves `0xD63D6549` are one). In a save job the StateName evidence is the save before the job's outfit parts.
`"takeOffKept": true` (and `kept=1` with `mode=unequip` on the lookup) is the Outfit editor's Take off (tested on a PS5: Lucia's also-worn glasses came off and stayed off after the game saved and loaded again; a hat isn't tested yet): it lets
an unequip through `kept_elsewhere` only for the item that is itself worn there (its wardrobe row flagged worn, its kit not in the outfit), and
then writes only that row's flag. An equip is refused with `kept_elsewhere` as before.

## Outfit editor (experimental)

- `GET /api/outfit-editor?file=` returns `outfiteditor.read`: per character the outfit worn (with `wornElsewhere`, the wardrobe rows worn outside its kits, and `takeOff`, those Take off can clear), the 11 outfit slots, the labels it may use, the StateNames (`states`: hash and word, where known), `shown` (each garment's StateNames in the evidence), `owned` (the garments in the character's wardrobe, `null` when it can't be read), `wholeOutfits` (the garment lists of the game's own outfits: a piece the character can't own is written only inside its whole outfit, `unowned_garment` otherwise), `untested` (catalogue garments no state is known for, `unknown_state` whatever the page picks) and `modelStates` (the state of a never-worn colour, from its model's other colours) and `problem`/`problemDetail`.
- `GET /api/outfit-editor/export?file=&who=&slot=` returns one slot as `{"format": "save-garage-outfit", "version": 1, "character", "slot", "label", "labelName", "flag", "kits": [[garment, state]]}`.
- `POST /api/garage/share {"file", "key": "<record id>"}` or `{"file", "keys": [...]}` (1 to 40) makes vehicle share codes of
  parked cars of that save (engine/vehicleshare.py; [vehicle-share.md](vehicle-share.md)). It returns `{"cars": [{car, code,
  key, model, label, plate, appName, length, tablesLength, plainLength, base, dropped, spot}], "file": "<the text of a
  .sgvehicle.json holding them all>", "fileExt", "experimental": true, "tested": true}` or `{refused, detail}` (`stale_item`,
  `share_not_parked`, `read_only`, `vehicle_active`, `share_no_record`, `record_shared`, `model_held_back`,
  `share_edition_car`, `share_unsupported`, `bad_request`). `dropped` counts what was left out (`trackerWords`,
  `trackerRows`, `marker`, `plateWords`, `cargoRows`). Nothing is written.
- `POST /api/garage/import {"file", "code": "SGV1-..."}`, `{"file", "text": "<the text of a .sgvehicle.json>"}` or
  `{"file", "car": {...}}` reads a shared car or file and holds each car against that save (`file` names the save, as
  everywhere). It returns `{"cars": [{car, code, summary, check, refused, detail, trial, sent, experimental, tested}]}`
  or `{refused, detail}` for what can't be read (`share_empty`, `share_too_long`, `share_not_code`,
  `share_outfit_code`, `share_version`, `share_checksum`, `share_bad_code`, `share_bad_file`, `share_too_big`,
  `share_base_changed`, `share_unknown_model`). Per car, `summary` is what the page shows (`plate`, `placeholder`,
  `appName`, `name`, `words`, `rows`, `parts` (mod slots the parts fill), `installed`, `upgrades`, `trunk`), `check` the
  catalogue's view (`label`, `class`, `tag`, `variant` (a standout or look the preset names), `edition`) and `refused`
  what Save Garage refuses it with against this save (`share_edition_missing`, `share_tracker`, `share_wrong_part`,
  `share_foreign_row`,
  `model_held_back`, `share_edition_car`, ...). With `"target": {"spot": "<spot id>"}` or `{"replace": "<car>"}` (and
  optionally `"plate"` and `"name"`) and one car, `trial` is the whole Garage edit tried on the save, `{log}` or
  `{refused, detail}`; nothing is kept. The page then sends the car as a `shared` Garage edit (below).
- `POST /api/outfit-editor/import {"code": "SG1-L-..."}` or `{"file": "<the text of a .sgoutfit.json>"}` reads a share code or an outfit file (engine/outfitshare.py; the format is in [outfit-share.md](outfit-share.md)) and returns `{"outfits": [{character, label, flag, kits, name?, pieces?}]}` or `{refused, detail}` (`share_empty`, `share_too_long`, `share_not_code`, `share_version`, `share_checksum`, `share_bad_code`, `share_bad_file`, `share_too_big`). Nothing is checked against a save there: the page puts the outfit into a slot of the Outfit editor's draft, and `check` and the save job check it as any outfit. The older `{"data": <export>}` returns `{character, slot, target}` or `{refused}`. `POST /api/outfit-editor/check {"file", "edit"}` returns `{problems, preview, pieces}` or `{refused, detail, pieces}` (`detail`: the garment, for a garment's refusal; `pieces`: each garment's own codes, `{who: {slot: {garment: [codes]}}}`, for the page's status of each piece). Neither writes anything.
- The change is the `outfitEditor` edit of the save job: `{"outfitEditor": {"lucia": {"slots": {"563e915a": {"kits": [["51a1206f", "44e21c90"]], "label": "cbe62f7c", "flag": 0}}, "acknowledgeUnverified": false}}}` (a slot set to `null` is emptied).
  `flag` is 0-999 in shape, and must be 0 on a record without garments. `acknowledgeUnverified` lets through only `unknown_state` (a known
  StateName word on a garment it wasn't seen on) and `unknown_label` (a game mission title no outfit uses). Never written, acknowledged or
  not: `unverified_garment` (a garment no catalogue entry or game-written record shows for the character), `unverified_flag` (a flag
  other than 0, the slot's own, or an exact copy's), `bad_state`, `bad_label`, `hides_outfit` (`equip.HIDES`) and `slot_clash` (two
  garments at one wardrobe slot). Refusals add `slot_worn` (the character's ActiveOutfitSlot). In a save job the Outfit editor runs before Saved outfits, so a copy skips a slot the editor set; a slot
  both set here and cleared under Saved outfits is refused with `outfit_slot_twice`.
- A record holds at most `maxKits` (60) garments; more is `too_many_kits`. Tested on a PS5 (pull request #115): records of 42 (Lucia) and 60
  (Jason) garments, copied from a game-written 100% save, were listed and could be worn. The game listed them under its own name for them, not as
  "Outfit".
