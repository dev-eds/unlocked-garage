<h1 align="center">
  <img src="assets/banner.png" alt="Unlocked Garage: edit your GTA VI story save on PS5. No jailbreak." width="100%">
</h1>

<p align="center">
  <a href="https://github.com/NotHGM/save-garage/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/NotHGM/save-garage?style=flat-square&labelColor=302b50&color=fa2889"></a>
  <a href="https://savegarage.dev/download"><img alt="Downloads" src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fsavegarage.dev%2Fapi%2Fstats&query=%24.downloads&label=downloads&style=flat-square&labelColor=302b50&color=fd5d62"></a>
  <a href="https://github.com/NotHGM/save-garage"><img alt="GitHub stars" src="https://img.shields.io/github/stars/NotHGM/save-garage?style=flat-square&labelColor=302b50&color=ff943c"></a>
  <a href="LICENSE"><img alt="Licence: GPL-3.0" src="https://img.shields.io/badge/licence-GPL--3.0-7d2569?style=flat-square&labelColor=302b50"></a>
  <br>
  <a href="#other-platforms-experimental"><img alt="Platforms: PS5, and Xbox, VIctory and Whiplash (experimental)" src="https://img.shields.io/badge/platforms-PS5%20%7C%20Xbox%20%C2%B7%20VIctory%20%C2%B7%20Whiplash%20%28experimental%29-7d2569?style=flat-square&labelColor=302b50"></a>
  <a href="https://savegarage.dev"><img alt="Website: savegarage.dev" src="https://img.shields.io/badge/website-savegarage.dev-fa2889?style=flat-square&labelColor=302b50"></a>
  <a href="https://savegarage.dev/support"><img alt="Support: leave a tip" src="https://img.shields.io/badge/support-leave%20a%20tip-fd5d62?style=flat-square&labelColor=302b50"></a>
  <a href="https://discord.gg/7EMQKtMX48"><img alt="Discord: join the community" src="https://img.shields.io/badge/Discord-join%20the%20community-5865F2?style=flat-square&labelColor=302b50&logo=discord&logoColor=white"></a>
</p>

<p align="center">
  <a href="https://savegarage.dev/download"><b>Download</b></a> &nbsp;·&nbsp;
  <a href="https://savegarage.dev/guides"><b>Guides</b></a> &nbsp;·&nbsp;
  <a href="https://savegarage.dev/faq"><b>FAQ</b></a> &nbsp;·&nbsp;
  <a href="https://savegarage.dev/support"><b>Support</b></a> &nbsp;·&nbsp;
  <a href="https://github.com/NotHGM/save-garage/issues/new/choose"><b>Report a problem</b></a>
</p>

<p align="center">
  <a href="https://discord.gg/7EMQKtMX48"><b>Join the official Save Garage Discord</b></a> &nbsp;—&nbsp; ask for help, share
  saves and findings, and hear about new releases first.
</p>

Unlocked Garage is a free, open-source editor for **GTA VI story-mode saves**: money, ammo, consumables and guns, stats,
levels, the 100% checklist and more.

- **PS5, through Garlic SaveMgr:** no jailbreak needed for the save itself. Save Garage downloads your GTA VI
  saves from [Garlic SaveMgr](https://github.com/earthonion/garlic-savemgr), the save manager you run on the console,
  edits them here, and writes them back through it. Nothing is installed on the PS5 by Save Garage.
- **Xbox Series, VIctory and Whiplash (experimental):** Save Garage opens and edits story saves from these, and writes
  them back as files in their own format. An Xbox save stays a file on this computer: Save Garage has no Xbox cloud
  connection, so you put the files on the console with the tool you use to copy saves. See
  [Other platforms](#other-platforms-experimental).

Unlocked Garage is a fork of [Save Garage](https://github.com/NotHGM/save-garage) by NotHGM: the editor, the 3D views, the save code and the credits are theirs, and this fork replaces the PS5 connection with Garlic SaveMgr.

Run it on your own Windows, macOS or Linux computer in one of three ways: **in your web browser** (the web-based
downloads, for all three), as a **desktop app** in its own window (an installer for Windows 10 and 11, and a .dmg for
macOS, notarised by Apple), or, from this source tree, as the **Tauri app** (`src-tauri/`, see
[docs/TAURI.md](docs/TAURI.md)).

> [!IMPORTANT]
> Official releases come only from this repository's [Releases](https://github.com/NotHGM/save-garage/releases) page,
> and every one since 1.30.0 is signed with Save Garage's release key. Copies and builds published anywhere else are
> not made or checked by NotHGM. The website, [savegarage.dev](https://savegarage.dev), links only to those releases
> and shows [how to check a download](https://savegarage.dev/safety#verify).

<p align="center"><img src="assets/screens/editor-overview.png" alt="The Overview of a save: Lucia and Jason with their strength, cardio and focus levels as rings and the cash they carry, and the BuckMe bank card" width="88%"></p>

## What's new in 1.51.0

A 3D wardrobe editor, a Mod shop for every car, a Police & emergency section in the Garage, a Teleport map that looks
like the game's, and faster send-backs. Recorded in Save Garage 1.51.0 on a real end-of-story save. Anything new that
isn't marked as tested on a PS5 is experimental: keep a copy of your save. The full list of cars is under
[Vehicles](#vehicles).

<table>
  <tr>
    <td width="50%" valign="top"><img src="assets/screens/wardrobe-3d-outfit-editor.gif" alt="The 3D Outfit editor: Lucia in 3D trying on a Hawaiian shirt and denim shorts from the clothes picker, turning all the way round, then a sweatshirt, a close-up of her face with the Face camera button and back to full body" width="100%"><br><b>3D wardrobe editor:</b> tap clothes to try them on Lucia or Jason, drag to turn. Outfits it writes are experimental, not tested on a PS5 yet.</td>
    <td width="50%" valign="top"><img src="assets/screens/garage-mod-shop.gif" alt="The Mod shop on a Chavos XS: a new front bumper, a roof rack, different rims and a blue paint shown on the car at once, each slot marked Will be changed, the car turned to the side and back, then Undo changes to this car" width="100%"><br><b>Mod shop:</b> the game's own parts for every car, shown on the car in 3D as you pick them. Experimental, not tested on a PS5 yet.</td>
  </tr>
  <tr>
    <td width="50%" valign="top"><img src="assets/screens/garage-police-light-bar.gif" alt="The Police '19 Buffalo in the Police &amp; emergency 3D preview with a City of Capri police livery, turning round while its roof light bar flashes red and blue" width="100%"><br><b>Police &amp; emergency:</b> the Police '19 Buffalo in the 3D preview, with one of its police liveries and the light bar flashing. The police look is tested on a PS5; the preview's livery is to look at, and the Mod shop writes one (experimental).</td>
    <td width="50%" valign="top"><img src="assets/screens/garage-police-emergency.png" alt="The Police &amp; emergency tab: group filters for All 23, Police 16, Sheriff and highway patrol, Slicktops 5, Fire and EMS 2 and Other, and cards for the Police '19 Buffalo, Police Tempesta, Alpha Bison, Enforcer Coquette, Valiant Tempesta, Police Bison 1800 and four Police Stanier G2 configurations, each with its light bar and PS5 test status" width="100%"><br><b>23 police and emergency looks</b>, each card saying whether a PS5 has tested it.</td>
  </tr>
  <tr>
    <td width="50%" valign="top"><img src="assets/screens/garage-standout-vehicles.png" alt="Standout vehicles under Edition &amp; Special: 54 vehicles with a search and a garage and spot picker, and photo cards for the '95 Cheetah (CLB Promo), '97 Penumbra FF (Snapmatic), Ahol Blista, Andrew Node's Thrax, Bareback Cypher, Black Moth Kamacho, Bloodbath Phoenix, Bourbon Windsor, Burnished Alvino and Charred Toros" width="100%"><br><b>54 Standout vehicles:</b> the game's standout looks of ordinary cars, with Experimental on.</td>
    <td width="50%" valign="top"><img src="assets/screens/send-check-cloud-problems.png" alt="Check my saves for cloud problems on the Send step: a manual save flagged as stored uncompressed with room an older send-back left behind, what a re-pack does, and a Re-pack 1 save button" width="100%"><br><b>Check my saves for cloud problems</b> (experimental), shown with a sample report.</td>
  </tr>
</table>

<table>
  <tr>
    <td width="33%" valign="top"><img src="assets/screens/teleport-game-map-2d.png" alt="The Teleport tab in Game map (2D): the whole of Leonida as a flat map in the style of the game's pause menu, with town names and the named spots" width="100%"><br><b>Teleport, Game map (2D)</b></td>
    <td width="33%" valign="top"><img src="assets/screens/teleport-game-map-3d.png" alt="The Teleport tab in Game map (3D): the game-style map tilted over Vice City, Vice Beach and Vice-Dale County, with the named spots and where the save loads in now" width="100%"><br><b>Game map (3D)</b></td>
    <td width="33%" valign="top"><img src="assets/screens/teleport-detailed-3d.png" alt="The Teleport tab in Detailed 3D: Vice City's buildings, motorways and the water by depth seen at an angle, with the county, city and town names" width="100%"><br><b>Detailed 3D</b></td>
  </tr>
</table>

<p align="center"><img src="assets/screens/send-back-progress.gif" alt="A send-back's progress on the Send step: Preparing the transfer, Waiting for Data Transfer on the PS5 with the reminder not to press the PS5's power button, PS5 connected, Sending your save file 1, 2 and 3 of 3, then Your save is back on the PS5" width="80%"><br><b>Send-back progress</b>, from preparing the transfer to "Your save is back on the PS5", shown with a sample send-back.</p>

## Support Save Garage

Save Garage is free and made in spare time. Tips keep it going: fixes after GTA VI updates, new features and testing on
a PS5. If it has saved you some time, you can leave a tip on **[savegarage.dev/support](https://savegarage.dev/support)**,
or with the **Support** button next to Help in the app. Tips are optional and unlock nothing: every feature is in the
free download, for everyone.

## See it in action

Short recordings of version 1.44.0, made with a test save. Click one to see it full size.

<table>
  <tr>
    <td width="50%" valign="top"><img src="assets/screens/flow.gif" alt="Clicking along Save Garage's step bar from Connect through Sign in, Pair, Download and Edit to Send back, each step's screen rising in as the picture above it changes" width="100%"><br><b>The steps:</b> from Connect to Send back.</td>
    <td width="50%" valign="top"><img src="assets/screens/editor-wardrobe.gif" alt="The Wardrobe and gear tab: dress typed into the search and a cocktail dress picked for Lucia, then Saved outfits, where Mall Rats, Dealer's Choice and The Cartel Heist are picked among Lucia's outfits tested on PS5" width="100%"><br><b>Wardrobe and gear:</b> search and pick, or add saved outfits.</td>
  </tr>
  <tr>
    <td width="50%" valign="top"><img src="assets/screens/editor-garage.gif" alt="The Garage tab: Customize on a parked '72 Tulip, Turbo and Nitrous ticked and GTA VI typed into its two plate boxes, with the plate drawn as the game shows it, then Add a car here on the free spot of the same garage and a Banshee added to it" width="100%"><br><b>Garage:</b> upgrades and a plate, then Add a car here.</td>
    <td width="50%" valign="top"><img src="assets/screens/editor-ammo.gif" alt="The Consumables tab: Max all consumables fills Adrenaline, Zombix, Cigarettes, Macizo Cigars, the Drip Vape, the Joint and both Manifesticks for Lucia and Jason, then Save edits to this save and the Edits saved sign" width="100%"><br><b>Consumables:</b> Max all consumables, then save.</td>
  </tr>
  <tr>
    <td width="50%" valign="top"><img src="assets/screens/editor-completion.gif" alt="The Completion tab: Pick courses opened under Shooting range gold medals, three 3-Point Range courses ticked one by one, then Pick all for all 42" width="100%"><br><b>Completion:</b> shooting-range courses raised to gold.</td>
    <td width="50%" valign="top"><img src="assets/screens/support.gif" alt="The Support heart next to Help opening a dialog with £1, £5, £10 and Another amount, each of which opens savegarage.dev, then Close" width="100%"><br><b>Support:</b> the heart next to Help.</td>
  </tr>
</table>

## See the results in game

Captured on a real PS5, after Save Garage took one save to **100% completion**, maxed its money, filled the garage and
the compendium, and unlocked every outfit for both characters. Click any shot to see it full size.

<p align="center">
  <img src="docs/media/100pct-completion.jpg" alt="The game's own Progress and Stats screen reading 100.0% completion: story 100%, optional tasks 100 of 100, gang operations 39 of 39, and every heist category completed" width="88%">
  <br><b>100% completion</b> on the game's own Stats screen — story, optional tasks, gang operations and every heist category.
</p>

<table>
  <tr>
    <td width="50%" valign="top"><img src="docs/media/lucia-outfits-clean.gif" alt="Lucia cycling through her saved outfits one after another: police, diver, jumpsuit, officer and dirt-bike gear" width="100%"><br><b>Lucia's saved outfits</b>, dropped straight into her slots.</td>
    <td width="50%" valign="top"><img src="docs/media/jason-outfits-clean.gif" alt="Jason cycling through his saved outfits one after another: police, costume party, mascot, SWAT, diver and football kit" width="100%"><br><b>Jason's saved outfits</b>, dropped straight into his slots.</td>
  </tr>
</table>

<table>
  <tr>
    <td width="33%" valign="top"><img src="docs/media/money-2million.jpg" alt="The in-game HUD showing a bank balance of $2,000,000" width="100%"><br><b>Money maxed</b> — $2,000,000 in the bank.</td>
    <td width="33%" valign="top"><img src="docs/media/vehicles-compendium.jpg" alt="The vehicle compendium pages filled in" width="100%"><br><b>Vehicle compendium</b> filled in.</td>
    <td width="33%" valign="top"><img src="docs/media/rhino-tank-ocean-drive.jpg" alt="A Rhino Tank parked on Ocean Drive at the waterfront" width="100%"><br><b>A Rhino Tank</b> parked on Ocean Drive.</td>
  </tr>
  <tr>
    <td width="33%" valign="top"><img src="docs/media/collectibles-cards-24.jpg" alt="The collectible card screen showing the full set, 24 of 24 found" width="100%"><br><b>Collectible cards</b>, the full set 24/24.</td>
    <td width="33%" valign="top"><img src="docs/media/activities-72-medals.jpg" alt="Shooting ranges showing every medal earned, 72 of 72 across 6 ranges" width="100%"><br><b>Shooting ranges</b>, every medal (72/72).</td>
    <td width="33%" valign="top"><img src="docs/media/challenges-complete.jpg" alt="The combat challenges screen with every challenge complete" width="100%"><br><b>Combat challenges</b>, all complete.</td>
  </tr>
</table>

## Contents

- **Using it:** [What's new in 1.51.0](#whats-new-in-1510) · [What you can change](#what-you-can-change) ·
  [Vehicles](#vehicles) · [Other platforms](#other-platforms-experimental) · [Before you start](#before-you-start) ·
  [How to use it](#how-to-use-it)
- **Privacy and updates:** [What leaves your computer](#what-leaves-your-computer) ·
  [The PS5 connection: Garlic SaveMgr](#the-ps5-connection-garlic-savemgr) · [Updates](#updates)
- **Help:** [Good to know](#good-to-know) · [Troubleshooting](#troubleshooting) · [Linux notes](#linux-notes) ·
  [Run from source](#run-from-source)
- **Project:** [Related](#related) · [Community](#community) · [Support, contributing and citing](#support-contributing-and-citing) ·
  [Credits and licence](#credits-and-licence)

## What you can change

Save Garage is a complete editor for **GTA VI story-mode saves** — the autosave and every manual slot — and most of what
it does takes a single click. The headline features:

- **Reach 100% game completion in one pass.** The **Completion** tab marks every stunt, discovers every animal, weapon
  and vehicle in the compendium, finishes challenges, races, ranges, video games and collectibles, reveals the whole
  map, unlocks all 62 story cheats, and works out the 100% figure the way the game does. A PS5 test with every option in
  one go made the game's own Stats screen read **100.0% completion**.
- **Fill your garage from more than 330 vehicles.** The **Garage** editor parks any of the game's cars and bikes, plus
  the three edition cars, into the free spots of the garages your save owns, up to the game's limit of 40, and a
  **Discover all** reaches every vehicle in the compendium. Change the **licence plate** of a car already parked in your
  garage. Nothing is bought and no money is spent.
- **Unlock all clothing, and the saved outfits.** The **Wardrobe** adds every garment, in every colour, for Lucia and
  Jason, and **Unlock all clothing for both** picks the lot in one click (on a nearly full save it picks as many as fit
  within 4,095 inventory slots and says how many were left out). **Saved outfits** drops ready-made outfits,
  18 more of Lucia's and seven more of Jason's among them, into each character's outfit slots, up to the 10 the game
  shows (PS5-tested for both: the game lists them and they can be worn).
- **Max your money.** Set the bank, Family Savings and cash for both characters to what the game allows, with **Make it
  spendable** to keep it so. An experimental **BuckMe** option pushes money past the tier cap, for players who want to
  try spendable money beyond what the game normally stores — not yet confirmed spendable on a PS5.
- **Every weapon, with its finishes and parts.** Add the guns a character doesn't carry yet, each built the way the game
  builds a gun you buy. An experimental panel then gives a character's guns every finish (camo or kit) and extra part
  seen in the reference saves, and fills in the weapons compendium. Weapon variants Save Garage adds can be equipped at
  the weapon locker (confirmed on a PS5 by Necrul).
- **Set all 54 profile awards, and max every stat.** Mark all 54 profile awards done and set the save progress behind 14
  of the 55 trophies — the game still decides whether to award a trophy — while **Max all stats** raises every stat that
  has a limit. Both are experimental.
- **Stats, trophies, the world and more.** 90 named stats, the trophy counters, the four capacity bars, health and
  armour, the time of day, a full map reveal across all 889 regions, relationships, skills and character levels — each
  one labelled by how far it has been tested.

Each area is labelled by how far it has been tested, and you can see it all working on a real PS5 in
[See the results in game](#see-the-results-in-game). The full breakdown — exactly what each area sets, and how safe it
is — is in the table below.

| Area | What | Status |
|---|---|---|
| **Money** | Bank account, Family Savings and cash for Lucia and Jason. Family Savings goes up to about $2,000,000. The bank goes up to what its own money boxes hold at your point in the story, because shops spend from those: $2,000,000 once BuckMe gives the Premium account. An experimental option goes past them with up to 100 extra $85,000 stacks ($8,500,000 more), but the game may not let you spend that money. A second experimental option, **BuckMe pending**, adds spendable money past that tier cap through the bank's own pending-deposit queue (the deposits the game is still clearing into checking), kept in one inventory slot and split into ledger chunks that clear as checking room opens up. Cash goes up to $20,000. | Tested on PS5, and on an Xbox by NeoK182 (Save Garage 1.50.0 on Windows x64, through the Xbox cloud transfer); the $85,000 stacks are experimental, and a player couldn't spend them (issue #8); BuckMe pending deposits are experimental and tested on a PS5 by NexusRisen: the money showed as pending in BuckMe and the game paid it into the account (issue #65) |
| **Ammo** | Every ammo type each character is carrying, named the way the game names it, with one click to refill to a full load (for example 300 assault rifle rounds), the most the game keeps; where the full load isn't known yet (grenades, sticky bombs, RPG and speargun ammo), up to 9,999. Also lists the weapons each character carries, and adds guns a character doesn't have yet: 15 for Lucia plus the grenade and sticky bomb, and 16 for Jason, each with the kit and default parts the game gives a gun you buy. An experimental panel can also give a character's existing guns every finish (camo or kit) and extra part seen in the reference saves, and fill in the weapons compendium (see [Good to know](#good-to-know)). | Ammo tested on PS5: the game keeps up to a full load and cuts larger amounts back to it. Adding guns tested on PS5: they show up in the loadout, as bought guns do; the finishes, extra parts and compendium discovery are experimental and not tested on a PS5 yet |
| **Consumables** | Its own tab, next to Ammo: fills Lucia's and Jason's Adrenaline, Zombix, Cigarettes, Macizo Cigars, Driip Vape, Joint and the Vitality and Pure Manifesticks to the most a character carries (3, 5, 40, 3, 2, 1, 5 and 5), one at a time with **Max** or all at once with **Max all consumables**. A character who has none of one gets them too, which takes one inventory slot. | Adrenaline, Zombix, Cigarettes and Macizo Cigars tested on PS5 for both characters (thanks to Cy9oz); the Driip Vape, Joint and Manifesticks not tested yet |
| **Wardrobe and gear** | <img src="assets/screens/wardrobe-3d-outfit-editor.gif" alt="The 3D Outfit editor: Lucia in 3D trying on clothes from the picker and turning round" width="420"><br>Adds clothing in every colour, makeup, piercings, hair, tattoos, phone cases and mods, weapons, edition items and weapon parts to Lucia's or Jason's inventory, from a catalogue of every item seen in a save, by category with a search, most of them under the game's own names (read from the game's item database). Nothing a character already has is added again, and nothing is worn or fitted: do that in the game. One click adds everything for a character, and **Unlock all clothing for both** picks every garment for Lucia and Jason at once: clothing, accessories and piercings, nothing else. Both leave out story items unless you include them, because a mission can get stuck when its outfit is already owned (the Mud Club race in Chapter 2 among them), and the luxury watches unless you include those: gang hideouts hand them out, and a hideout's watch may not count as picked up when you already own it ([#116](https://github.com/NotHGM/save-garage/issues/116)). Most items were only seen in saves another tool had edited, so the game may drop some; the list says which are from a game-written save, 1,466 garments the game kept on a PS5 among them, and which come from the game's own outfits (Jason's police caps and duty shirt). The page counts what the picks add, because the Autosave can only grow so far (2,080,000 bytes). **Saved outfits** copies ready-made outfits into Lucia's and Jason's outfit slots: the outfits of two finished saves (thanks to slaysohard on Discord for the saves), 18 of Lucia's captured with the Leonida mod menu or built from captured pieces, such as Mall Rats, Prologue, The Cartel Heist, Day Release and three VCIA Takedown looks, and seven of Jason's captured the same way, such as VCIA Takedown, Soldier and Bird in the Hand, and Lucia's bunny pyjamas, built from the game's own outfit data. Each goes into the first empty outfit slot, up to the 10 saved outfits the game shows a character, or replaces one you pick. A slot the game emptied itself (a name left with no garments, which the game doesn't list) counts as empty, so a save showing one outfit in the game no longer reads as full. Cards say what PS5 testing showed (permanent gloves, say, or a prop that stays only when the outfit is worn from a car trunk). The **Outfit editor** builds or changes a saved outfit piece by piece (thanks to marczukmichal): garments, how each is worn (a T-shirt tucked in, say), the name, a copy to another slot or save, and JSON export and import. It writes only garments, names and flags the game has written, and refuses a piece that hid an outfit on a PS5 or two garments for one part of the body, since one bad piece hides the whole outfit in the game. **Equip item by hash** puts one wardrobe garment on or takes it off, for items the in-game wardrobe doesn't list. Under the outfit worn, the Outfit editor can take off an item the game keeps outside the outfit, such as a hat or glasses (thanks to Tushar49). The section has five tabs: Clothing & style, Weapons & gear, Saved outfits, Outfit editor, and Tools & hair. **From 1.51.0 the Outfit editor and Saved outfits show Lucia or Jason in 3D wearing the outfit**, from Save Garage's own models exported from the game's files and hosted at savegarage.dev: every change (a piece added, removed or swapped, Take off and Keep on) shows at once, and the Outfit editor is one simple flow: choose Lucia or Jason, choose one of the outfits (cards with the pieces' pictures), tap clothes to try them on, and Save outfit. The character in 3D is the centre of it, with camera buttons (full body, face, top, legs, shoes) and drag to turn; under it, "What you're wearing" lists each piece with its picture (tap the picture to take it off, with Undo) and one plain status: OK, "Will be added to your wardrobe" (a catalogue piece the character lacks, added in the same save, experimental) or "Won't show in the game" with a Why. The clothes picker has a few categories with icons (tops, bottoms, shoes, hats and masks, glasses, jewellery, underwear and swim, full outfits, other), their kinds once one is picked, a search, and picture tiles with each colour as a round swatch; tapping a worn tile takes it off again. On a phone the picker is a sheet at the bottom. The check runs by itself after each change, so a problem shows on the piece before you save. Everything technical (the name and flag, how each piece is worn, adding a piece by its code, Duplicate to, copy to another save, export and import) is under Advanced options, closed by default. A costume piece the character doesn't own and can't be given (no wardrobe item) is written only inside the game outfit it comes with, or when that outfit allows it (experimental): a player's outfit mixing three such pieces was hidden in the game. High detail is the default on a computer and Light on a phone; keyboard arrows turn the model. A piece without a model is marked "No 3D model", and without the models (or WebGL) the outfit shows as before. A body-slot preview shows which parts of the body an outfit covers and flags two garments for one slot or a garment that hid an outfit on a PS5; garments with a 3D model have View in 3D; and Set photo keeps a screenshot of your own for an outfit on this computer, never uploaded (thanks to NexusRisen). | **Fix Lucia's look after a story hairstyle** (Tools & hair) tested on a PS5 by presidentsdaughter: on a manual save, the 6 piercings stuck in her look were gone in the game (on the Autosave the game had saved over the edit). Removing a character's hair, make-up and tattoos (for shops a full catalogue broke) tested on a PS5 by albi, shadowrx_, Spiker and WWRRRYYYYY: hair and tattoos could be changed in the shops again. Clothing tested on PS5: it shows in the wardrobe once the save loads, and the 1,466 PS5-kept garments stay after the game loads and saves again. Saved outfits tested on PS5 for Lucia and Jason: the game lists them under their names and they can be worn, and with the sixth slot left empty the wardrobe lists all ten ("10/10 outfits created"). Writing an outfit into a slot the game emptied is not tested on a PS5 yet. Lucia's bunny pyjamas (Overnight Charges, from the game's own outfit data) tested on a PS5: listed and wearable. Jason's police caps and duty shirt (from the game's own outfit data) are not tested on a PS5 yet: the game may drop them. Weapon variants tested on a PS5 by Necrul: with their unlock state set (1.44.1), they can be equipped at the weapon locker. The other items, and whether everything stays after the game saves and loads again, not tested yet. The Outfit editor is experimental: outfits written by the contributor's first version showed in a PS5 wardrobe and could be worn, and 1.50.0's editor is tested on a PS5 by pxrpxo: Lucia's bunny pyjamas with a police belt and gloves added in it showed in the game and could be worn. The checks added in 1.51.0 aren't tested on a PS5 yet. Its Take off tested on a PS5: Lucia's also-worn glasses came off and stayed off after the game saved and loaded again (a hat isn't tested yet). An outfit can hold up to 60 garments, tested on a PS5: outfits of 42 garments (Lucia) and 60 (Jason), copied from a game-written 100% save, are listed and can be worn. The game listed them under their own names (the Nudist outfits), not as "Outfit"; they undress the character, and the anatomy stays covered. Players on Discord report that lying down on a bed and getting up again shows it outside the wardrobe (not tested by us). Equip item by hash is experimental: only the vest is checked against game-written saves; in a PS5 test Jason's sports gloves didn't show (they are now refused), and in another Jason wore the Senator mask when the save loaded but not after the game saved and loaded again. Masks and some face items come off when the game saves and loads again; add the outfit with the mask to a car trunk, or wear it from the wardrobe |
| **Garage** | <img src="assets/screens/garage-mod-shop.gif" alt="The Mod shop on a Chavos XS: a front bumper, roof rack, rims and paint swapped on the car in 3D" width="420"><br>Every car it can add, by name, is under [Vehicles](#vehicles). Parks cars in free spots of the garages the save owns, picked from the game's vehicles, each in a spot you can choose; adds the three edition cars (the GTA+ Elegy, the Ultimate Edition Dominator Buggy and the '55 Stanier); gives garages and properties, with the $0 "Vice City Real Estate" record the game writes for a purchase; and changes the plate of a car parked in your garages. The Tempesta and the '19 Buffalo can come with a police look, a patrol car's markings and light bar. Every police and emergency look has its own **Police & emergency** tab: cards in groups (Police, Sheriff and highway patrol, Slicktops, Fire and EMS, Other), each with its base model, the game's configuration number, its roof light bar or none, and whether a PS5 has tested it, added with a spot like any car. Every one of these police and emergency looks is added with Experimental off (from 1.51.0), each card still saying whether a PS5 has tested it. Its 3D preview shows the car in a showroom (clear-coated paint, studio light, a floor with a shadow, a turntable) from the Save Garage 3D assets when their address is set: the car's own police configuration, with its light bar flashing, painted in any colour of the car's palette, in high detail on a desktop or a lighter version for phones; otherwise, when the models have no car for it, the list says so (No 3D model yet). Three of the game's own police cars from its Law & Order set can be added the same way, without the tracker the game gives them: the Enforcer Coquette, the Valiant Tempesta and the Alpha Bison (research by someasshole). Also with Experimental on, under **Edition & Special**, 54 **Standout vehicles**, the game's standout looks of ordinary cars (Yago's Elegy, the Purple Drank Emerus, Dre'Quan's Widebody Dubsta and more), each with its own parts and wheels and a photo, into a free spot of a garage the save already owns (recipes, PS5 tests and photos by DKSus17). So can 21 more police and emergency looks read from the game's own vehicle data, each named with the game's configuration number, among them slicktops (police cars with no roof light bar: the Tempesta, Bison 1800, '19 Buffalo, Gauntlet Hellfire and '07 Buffalo), four Stanier G2 patrol cars, an ambulance and the Pumper fire truck. Cars it adds or puts in as a replacement come without a tracker, and **Remove tracker** takes the tracker out of a car parked in your garages that has one (one added by an earlier version or another editor, or one the game gave a tracker of its own), since a mod shop can refuse a car with a tracker (thanks to someasshole, whose research found what a tracker is in a save). An experimental switch unlocks tracker removal early, so a mod shop customises cars with an advanced tracker before Randy's Mamba mission. **From 1.51.0 the 3D editor tab** shows every car parked in your garages and every car you're adding in 3D, from Save Garage's own models (clear-coated paint in the car's real colour, see-through glass, chrome, decals for liveries, high detail on a computer), and lets you pick its bumpers, spoiler, skirts, hood, exhaust, wheels, livery and the rest of the game's own parts for that model, one part per slot, shown on the car at once; saving writes them into the car's record the way the game writes a mod-shop purchase (experimental, not tested on a PS5 yet). Paint colours are shown only. Up to 40 vehicles, as the game allows. Safehouses, impound lots and garages that are never on sale are behind the Experimental switch at the top of the Garage tab. Nothing is bought and no money is spent. | A car added with a record tested on PS5: the game delivered it. The police Tempesta and '19 Buffalo tested on PS5: they arrive with the police look and can be fuelled. The Enforcer Coquette tested on a PS5 by someasshole, built TwistIt's way; the Enforcer Coquette and the Valiant Tempesta added by Save Garage tested on a PS5 too: delivered and working. The Alpha Bison not tested on a PS5 yet. Of the police and emergency looks from the game's vehicle data, the '19 Buffalo slicktop (config 7) tested on a PS5: delivered and working; the others not tested on a PS5 yet. Mods and liveries written by the 3D editor are experimental and not tested on a PS5 yet: what they write is what the game writes for a mod-shop purchase in its own saves. Trackers: up to 1.49.0 Save Garage added 33 models with a tracker in their record (the V-STR, the Toros and the Police '19 Buffalo among them) and the police Tempesta with a tracker row; taking a car's tracker out made a mod shop accept it, tested on a PS5 by someasshole. Adding cars without one tested on a PS5: a Toros, a V-STR and a Police '19 Buffalo added on a save from before Randy's Mamba mission each went into a mod shop with no tracker message. Remove tracker tested on a PS5: a Toros 1.49.0 added with a tracker, which a mod shop had refused, went in after Remove tracker, and so did the police '19 Buffalo and police Tempesta. A car the game builds for the first time may still get a tracker of its own, which Remove tracker takes out once the game has saved the car. The Standout vehicles tested on a PS5 by DKSus17 (4 Dec 2026): all of them loaded, worked and stayed after saving and reloading, added by his pull request on the 1.45.0 writer with their trackers; added without a tracker, as this version does, not tested on a PS5 yet (experimental). The Rhino Tank, Brigade, '20 Marshall and '92 Patriot tested on PS5: call them with the phone's vehicle app. Tracker removal tested on PS5 on a Chapter 3 save (a car Save Garage added could be modded); it is experimental because Randy may not offer that mission afterwards. Changing a parked car's plate tested on PS5. Since 1.51.0 every car shows the plate its record holds ("No plate saved" for the game's BOB RU placeholder, "No plate yet" for a car without a record), and Customize opens a plate editor on every parked car with a record: a placeholder plate or a street-form record can be changed too, but that isn't tested on a PS5 yet (experimental). A plate for a car you add: a record can carry one of the game's 923 `plate_text` part words (20 of the 56 donor records do), which stands for a fixed plate string and which the game shows instead of the plate bytes, so a plate written without removing it was lost; Save Garage now takes that word out whenever you give a plate (PS5 Pro, system software 14.40.00.05, 6 Dec 2026: a parked Comet S2 with the word dropped showed `GT3 RSS` when called with the phone, a Comet S2 look added with a plate and a car carried over with a plate kept theirs; an add without a plate keeps the build's word). The other cars, properties and parking spots not tested yet; the properties behind the switch are experimental |
| **Stats** | 90 stats named the way the game's own stats screens name them: 100% completion, time played, health, stamina and focus overpowers and buffs, distance, money earned, wanted stars, kills, shots fired, vehicles stolen, fish caught and more. Each one has a sensible maximum: the game's own total where there is one (130 stunt jumps, 80 challenges, 8 vaults), otherwise a cap far above a long playthrough. Times stop at 596 hours per character, because the game's clock wraps past about 1,193 hours for both together. | Tested on PS5, except distances and the story and styles percentages; a PS5 showed 9,999 hours as 454, and 596 hours as written |
| **Trophy counters** | Stunts, challenges, discoverables, collectibles, collectible cards and vaults robbed. | Tested on PS5 |
| **Completion** | Marks every stunt done (all 130 jumps, base jumps, under-the-bridge flights and knife flights, with the county counters of Progress > Stunts), discovers every animal and seen weapon in the compendium and every kind of shop and place on the map, completes challenges by category, adds all 8 gym memberships, completes the meditation spots, marks every robbery location and vault fully hit (banks and payday loan stores with registers and safe taken, as the game writes them, and the 14 liquor stores, Dutch Courage among them), records the fencing still missing, completes races, ranges, video games, pool, mini golf, drone trials and Bret's decks (unlocking the video games, race series, race challenges and drone venues in the game's menus as it goes), scores all 100 basketball hoops and completes each finished county's hoop map category (Kelly, Leonard and Lummox once the game has made theirs), fills the vehicle compendium (base models, with a Discover all that reaches every vehicle: emergency, military, truck, industrial and off-road too, each counted on its own page as an all-cars-discovered save does) and marks every collectible card (for the checklist line only: you don't get the cards, the cards stay on the map, and Don't Touch My Deck doesn't count them, [#121](https://github.com/NotHGM/save-garage/issues/121)), luxury watch and identified magazine found (book swaps, magazine styles, cocaine flamingos, the underwater and WAiNK scan targets, Kenton's sets, the other collectibles, and counter-only optional tasks and gang operations as experimental options that make a save read 100% as the 100% reference saves do), each with the counters the 100% checklist reads, then works out the 100% figure the way the game does. Shows the game's whole 100% checklist, what each line can be set to, and the new 100% figure before you save. A line a save already reads as done, but that an older version wrote without a later fix, shows as "Done, can be updated" with **Apply again**. Also unlocks all 62 of the game's story cheats, with an option to use them before the story ends, and lists each one with what it does, its button sequence and whether this save has it. **Missed events** re-offers the Chapter 3 "1010 x Grotti Collab" once it can no longer be started ([#68](https://github.com/NotHGM/save-garage/issues/68)). It also shows whether the "No Paws Clause" night encounter was missed, and can re-offer it (experimental, not tested on a PS5 yet): besides the five flags 1.50.0 removed, it now clears the records that mark the encounter as over and restores the one that waits for it, found in saves dewrano made before, during and after the encounter. **Story fixes** (experimental) repairs the Chapter 4 softlock where Raul won't call Lucia for Raul's Plan, and is only offered on a save that shows that bug's sign: it moves one story-flow step back to active and changes nothing else. **Gang hideout watches** (experimental, not tested on a PS5) is for a hideout that keeps saying its key items aren't all collected when only a luxury watch is left ([#116](https://github.com/NotHGM/save-garage/issues/116)): it is only offered when the hideout's watch isn't picked up and the character already owns that watch, and it takes the watch out of the wardrobe so the pickup can give it again. Watches from looted hideouts, Jason's Halifax watch and watches known to come from a collectible are kept. **Clear gang operations already found** (experimental, tested on a PS5 by NexusRisen, [#128](https://github.com/NotHGM/save-garage/pull/128)) clears an operation you've found and emptied of every item you've seen, in its own record, on the map and in the stats, as the game records a clear; operations not found yet or with no record in the save are refused, and a hideout stuck on an owned luxury watch (#116) is cleared with its watch marked picked up. The shooting ranges line also writes each course's own medals in the ranges the game has opened, as a 100% save holds them (the 42 course ids from NexusRisen's pull request, kept by his PS5), aimed at the medal the map shows ([#117](https://github.com/NotHGM/save-garage/issues/117); tested on a PS5 by sauronshotdogs and .88888: the map shows gold). The range rewards (the exclusive guns like the Pocketblast DSG and the silver and gold finishes) unlock in the game once you start a challenge at each range, even if you fail it. A range you've never opened gets no medals: open it once, then Apply again. | A save with every option loads and plays on PS5, and the game's 100% screen shows every line as written, the experimental options included; a PS5 test with every option in one go made the game's Stats read 100.0% completion; gym memberships and map discoveries confirmed in game too. With 1.51.0's Apply again, tested on a PS5 by sauronshotdogs ([#117](https://github.com/NotHGM/save-garage/issues/117)): the shooting ranges show gold on the map as well as at the range (.88888 saw gold medal icons on every course on the map on a PS5 too), the reward gun came once he completed the one range his save hadn't opened yet, the silver and gold weapon finishes came once he started and failed a challenge at each range, and the finished drone routes gave the drone at the residence. The race challenge medal the map shows (since 1.51.0 a gold also raises it where the game has made it; before, the map could keep a silver) is experimental: in the same test the map still showed the Motocross Stunt Run, BMX Stunt Run and Cycling Trial as not done or at bronze or silver. Not checked yet: the stunt icons and the Fleeca - Tequesta vault on the map, the compendium's own pages, and the additions from Flailes' pull requests #96 to #102 (stunt county counters, liquor stores, bank registers and safes, the activity menu unlocks and the hoop and Ahol map categories) through Save Garage itself, though the same values were kept by Flailes' PS5. Unlocking the cheats isn't tested on our PS5 yet (EizoVoid tested 61 of them on a PS5; Super Jump's unlock ID is recovered and not PS5-tested yet); Nemzi unlocked all 62 with Save Garage on a PS5, and Nass could see them in the game but not use them. Re-offering the 1010 x Grotti Collab tested on a PS5: sk666 finished the task and got the car and the garage. It also worked on an Xbox for NeoK182 (1.50.0, Windows x64): the task could be started again; and for jays8043, through the Xbox send-back. Re-offering No Paws Clause the 1.50.0 way (the five flags only) didn't work on a PS5: dewrano checked about ten in-game nights and the encounter never came back. His saves from before and after the encounter then showed what 1.50.0 missed, and 1.52.0's re-offer clears that too; it needs a PS5 test. The Raul fix (a fix shared on r/RockstarSupport) is reported working on a PS5 by two players and isn't tested on our PS5 yet. Races and drone trials with each race's own record (for the races whose records are known), and Apply again on the hoops, tested on a PS5 in 1.49.0: the Earn Cash, Not Kudos and Top Fun trophies came, and the basketball page showed 100 of 100 hoops, the shots and the Eris challenge ticked |
| **World** | The time of day (the date stays the same), health up to overpowered, and full armour for both characters. Reveals the map: clears the fog of war from all 889 of the map's regions and marks every region visited, or all but one named region you pick, so you uncover the last one in the game for The Goodtime State trophy. The region left keeps its fog, and so may a few nearby areas the saves can't tell apart from it (the three islands stay covered together). Leaving one works only on a save where that region isn't revealed yet: a region already on the map can't be covered again, so on a save with every named region revealed the option is off. For Lucia and Jason: fills the special meter, raises the skills (to 60, the most the game itself wrote, to 99, or to a value you pick; never lowered), sets the criminal profile to Professional or Hardened (the two a PS5 has shown for a score; thanks to someasshole; Lucia's may stay where the story holds it), sets the strength (1 to 5, Jason 1 to 4), cardio and focus (1 to 4) levels (and fixes a Jason strength 5 an older version wrote), sets the health, stamina, melee and focus bars (0 to 100), and gives a character's vest full armour when it has none (the game shows armour only while the vest is worn), and can put the vest on in the save so the armour shows without a wardrobe visit. **Remove body armour** takes a character's vests out of the save (worn or in the locker) for the game's vest colour bug, so you can buy a new vest and pick its colour ([#95](https://github.com/NotHGM/save-garage/issues/95)). Sets their relationship within the limits the story allows at that point. | The time of day, health, armour, the vest and the map reveal tested on PS5 (the armour shows once the vest is on), and the four bars; leaving one region tested on a PS5 by .88888: entering the region left popped The Goodtime State (on a PS5 test save whose map already had that region, it left no fog, which is why it needs a region not revealed yet); keeping the left region's fog is new in 1.50.0 and not tested on a PS5 yet; the special meter and putting the vest on in the save not tested yet; removing body armour is experimental and not tested on a PS5 yet; the criminal profile tested on a PS5 for Jason (set to Professional, it showed Professional), while Lucia set to Professional still showed Irredeemable, so hers is experimental: her profile's level holds it (the breaking points; Override the hold resets it, not tested on a PS5); skills, levels and relationship are experimental |
| **Teleport** | <img src="assets/screens/teleport-game-map-3d.png" alt="The Teleport map in Game map (3D), tilted over Vice City with the named spots" width="420"><br>Where the save loads in, in its own tab with a map of Leonida. **From 1.51.0 a view switcher sits above the map:** **Game map (2D)** and **Game map (3D)** in the style of the game's pause menu, and **Detailed 3D** (phones start on the flat game map, and a browser without WebGL gets the flat map). Detailed 3D shows the water by depth, beaches, parks and woods, the roads (motorways wider than streets, bridges at their height), the buildings, and the game's own county, city and town names. With a Save Garage assets address set, the game's distant city models replace the map's building boxes near the camera. Place a marker with a click, a tap or the arrow keys, pick a named spot from a searchable list, or type an x, y and z. The map and the heights are derived from the game's own files: a marker stands on the game's walkable ground (its navigation mesh) at street level in its 8 m square, plus 1.5 m so the player drops a little rather than loading into the ground, or on the **Lowest level** or an **Upper floor or roof** when you pick one. Water and places where no one can walk are refused. Only the character the save was made as moves, and the car they parked stays. | Experimental, doesn't fully work yet: street markers loaded on a PS5 in the owner's test, but a rooftop or upper-floor marker can load the player under a bridge or overpass (the page warns where the upper surface is probably a road deck). Keep a backup |
| **All stats** | Every one of the 23,760 stats in the save, searchable, with the game's own wording for the stats it shows and recovered names for most of the rest. Where a real name is still unknown, a plain description of what the stat holds is shown instead, so 99% of the rows in a full-story save read as words. | Can break your save |
| **Save data** | Every section of the save, with names for 64 of the 82 sections and 610 of the 843 keys. Values that are the ID of a known item, stat, place, mission, news article or social media post show its name or opening words. Any number or true/false value can be changed; text, the story flow, heists, vehicle records and the map's fog stay read-only, and the fields the World tab edits keep to its limits. | Can break your save |
| **Trophies** | The PS5 trophies themselves are not editable. The Trophies page sets the save progress behind 12 of the 55 (checklist lines, stunts, the map), and can mark all 54 profile awards done, which a 100% completion save holds complete, now on an ordinary played save too, not only the fully complete reference saves the edit was built against. The game decides whether to award a trophy. Don't Touch My Deck is no longer offered: marking the collectible cards found doesn't give you the cards or the card sets, and on a PS5 the trophy stayed at 0 of 3 ([#121](https://github.com/NotHGM/save-garage/issues/121)). The awards haven't been tested on a PS5. | Experimental |
| **Max all stats** | The Stats tab's Max all stats raises every stat that has a limit to it, never lowers one, and leaves the percentages to the Completion tab. Each value goes through the ordinary stats edit that PS5 tests kept, but the bulk button itself is new. | Experimental |
| **Languages** | The app in English (the default), Deutsch, Nederlands, Français, Español, Português (Brasil), Italiano, Polski, Русский, العربية (right to left), 日本語, 한국어 and 中文（简体）. Pick one at the top of the page; the choice is remembered. Names from the game stay as the game writes them. The translations were made with the help of AI, not by native speakers, so corrections are welcome as an issue or pull request (`ui/i18n/<language>.json`). | |

Every edit in the app carries one of those labels, so you always know how safe it is. Edits are always applied to
your original save, and the original is backed up on your computer before anything changes.

<p align="center"><img src="assets/screens/editor-money.png" alt="The Money tab: the BuckMe card, cash for Lucia and Jason, and the bank up to what its own money boxes hold" width="49%">&nbsp;<img src="assets/screens/editor-guns.png" alt="The Ammo tab: picking guns Lucia doesn't have yet, with a picture of each" width="49%"></p>
<p align="center"><img src="assets/screens/editor-completion.png" alt="The Completion tab: the game's 100% checklist, from 67.51% to 89.81% after picking everything" width="49%">&nbsp;<img src="assets/screens/editor-world.png" alt="The World tab: Lucia's special meter, skills, and her strength, cardio and focus levels as rings with Lower and Raise" width="49%"></p>

## Vehicles

The **Garage** tab adds vehicles to the garages your save already owns, each into a free spot you choose. Nothing is
bought and no money is spent, and every car goes in without a tracker, so a mod shop takes it. Here is everything it
can add, with how far each part has been tested.

### How many vehicles you can add

- **Up to 40 in total.** The game's phone lists 40 vehicles at most, and impounded, stored and undelivered edition cars
  count towards that. When a save is full, Add is greyed out and the page says why.
- **Add a car:** 163 of the game's cars and bikes with Experimental off, and 328 with Experimental on. A car added with
  a record was tested on a PS5: the game delivered it. **Discover all** also marks every vehicle as found in the
  compendium.
- **Police & emergency:** 23 police, slicktop, fire and EMS looks, listed below.
- **Edition & Special:** the three edition cars, 54 standout vehicles and six special vehicles.

### Police and emergency vehicles

Every police and emergency look has its own **Police & emergency** tab in the Garage, with a 3D preview of the car in
its police configuration and its roof light bar flashing. Each one is the game's own police parts (light bar where it
has one, markings and lamps) on the normal car, so it takes fuel and a mod shop can work on it. Since 1.51.0 they are
added with Experimental off, and each card says whether a PS5 has tested it. The Enforcer Coquette, Valiant Tempesta and
Alpha Bison are three of the game's own police cars from its Law & Order set (research by someasshole). The looks
named with a configuration number come from the game's own vehicle data.

<p align="center"><img src="assets/screens/garage-police-light-bar.gif" alt="The Police '19 Buffalo in the Police &amp; emergency 3D preview with a City of Capri police livery, turning round while its roof light bar flashes red and blue" width="70%"></p>

| Vehicle | Base model | Roof | PS5 |
|---|---|---|---|
| **Police '19 Buffalo** | '19 Buffalo | Light bar | Tested |
| **Police Tempesta** | Tempesta | Light bar | Tested |
| **Enforcer Coquette** | Coquette D10, configuration 1 | Light bar | Tested |
| **Valiant Tempesta** | Tempesta, configuration 3 | Light bar | Tested |
| **Alpha Bison** | Bison 1800, configuration 31 | Light bar | Not tested yet |
| Police Bison 1800 (config 18) | Bison 1800 | Light bar | Not tested yet |
| Police Stanier G2 (config 6) | Stanier G2 | Light bar | Not tested yet |
| Police Stanier G2 (config 16) | Stanier G2 | Light bar | Not tested yet |
| Police Stanier G2 (config 17) | Stanier G2 | Light bar | Not tested yet |
| Police Stanier G2 (config 18) | Stanier G2 | Light bar | Not tested yet |
| Police '19 Buffalo (config 3) | '19 Buffalo | Light bar | Not tested yet |
| Police '19 Buffalo (config 8) | '19 Buffalo | Light bar | Not tested yet |
| Police '99 Stockade (config 10) | '99 Stockade | Light bar | Not tested yet |
| Police Gauntlet Hellfire (config 15) | Gauntlet Hellfire | Light bar | Not tested yet |
| Police Coquette D10 (config 12) | Coquette D10 | Light bar | Not tested yet |
| Police Landstalker XL (config 4) | Landstalker XL | Light bar | Not tested yet |
| **Police '19 Buffalo slicktop (config 7)** | '19 Buffalo | Slicktop (unmarked) | Tested |
| Police Tempesta slicktop (config 22) | Tempesta | Slicktop (unmarked) | Not tested yet |
| Police Bison 1800 slicktop (config 21) | Bison 1800 | Slicktop (unmarked) | Not tested yet |
| Police Gauntlet Hellfire slicktop (config 14) | Gauntlet Hellfire | Slicktop (unmarked) | Not tested yet |
| Police '07 Buffalo slicktop (config 3) | '07 Buffalo | Slicktop (unmarked) | Not tested yet |
| Ambulance (config 4) | Ambulance | No light bar | Not tested yet |
| Pumper (config 0) | Pumper fire truck | Light bar | Not tested yet |

Tested means a PS5 delivered the car and it worked, and Remove tracker worked on it. The tab groups them as Police (16),
Slicktops (5) and Fire and EMS (2); Sheriff and highway patrol stays empty, because the game's vehicle data doesn't say
which department a police car belongs to.

<p align="center"><img src="assets/screens/garage-police-emergency.png" alt="The Police &amp; emergency tab: group filters for All 23, Police 16, Sheriff and highway patrol, Slicktops 5, Fire and EMS 2 and Other, and cards for the Police '19 Buffalo, Police Tempesta, Alpha Bison, Enforcer Coquette, Valiant Tempesta, Police Bison 1800 and four Police Stanier G2 configurations, each with its light bar and PS5 test status" width="88%"></p>

### Standout vehicles (experimental)

With Experimental on, **Edition & Special** lists 54 of the game's standout looks of ordinary cars, each with its own
parts, wheels and a photo, from DKSus17's research ([#92](https://github.com/NotHGM/save-garage/pull/92)). DKSus17 tested
all of them on a PS5 (4 December 2026): they loaded, worked and stayed after saving and reloading. That test added them
with their trackers; Save Garage now adds them without one, which is not tested on a PS5 yet. Thanks also to drip.zk for
the donor save behind Dre'Quan's Widebody Dubsta. Police standouts are under Police & emergency instead.

| Standout vehicle | Base model | Standout vehicle | Base model |
|---|---|---|---|
| '95 Cheetah (CLB Promo) | '95 Cheetah, supercar | KD's SFB 1000 | SFB 1000, bike |
| '97 Penumbra FF (Snapmatic) | '97 Penumbra FF, coupe | Midnight Sun Avarus | Avarus, bike |
| Ahol Blista | '85 Blista, coupe | Midsummer Erode | Erode, bike |
| Andrew Node's Thrax | Thrax, supercar | Monarch Avarus | Avarus, bike |
| Bareback Cypher | Cypher, coupe | Moses' Sultan | Sultan, sports car |
| Black Moth Kamacho | Kamacho, SUV | Murica Dominator | Dominator ASP, muscle car |
| Bloodbath Phoenix | '77 Phoenix, muscle car | Nightlight Schafter | Schafter S, sedan |
| Bourbon Windsor | Windsor Drop, coupe | Pink Gin Tulip | '78 Tulip M-100, muscle car |
| Burnished Alvino | Alvino V1, bike | Pink Licorice Astron | Astron, SUV |
| Charred Toros | Toros, SUV | Preziosa Cheetah | '95 Cheetah, supercar |
| Cherry Bomb Chino | '65 Chino, muscle car | Purple Drank Emerus | Emerus, supercar |
| Cultivator Sandking | Sandking XT, pickup | Rocket Slamvan | '56 Slamvan, muscle car |
| Dante's Vitello | Vitello, supercar | Royal Ruby Emerus | Emerus, supercar |
| Darkling Dominator | Dominator ASP, muscle car | Rumpo de Apollo Aggregates | Rumpo, van |
| Devil's Rope Gauntlet | Gauntlet Hellfire, muscle car | Sandblasted Cliffhanger | '72 Cliffhanger, bike |
| Dogfight FCR | FCR 1000, bike | Searing Zombie Bobber | Zombie Bobber, bike |
| Dolce Vita RSX | Itali RSX, supercar | Seashell Boomazoom | Boomazoom, bike |
| Dragon Gate Furia | Furia, supercar | Springtime Sungrazer | '61 Sungrazer, sedan |
| Dre'Quan's Widebody Dubsta | Dubsta, SUV | Teniente Manana | '77 Manana, muscle car |
| DriveShaft Devanity | '59 Devanity, muscle car | Third Eye Youga | '74 Youga, van |
| Endurance Mamba GT | '64 Mamba GT, sports car | Trippin' Picador | '72 Picador, muscle car |
| Firebug Dominator | Dominator, muscle car | Tropical Manchez | Manchez, bike |
| Freddie's Dubsta | Dubsta, SUV | Truth & Justice Caracara | Caracara 4x4, pickup |
| Ghosts Exposed Parkland | '71 Parkland, sedan | Tsunami Zorrusso | Zorrusso, supercar |
| Gold Rush Tempesta | Tempesta, supercar | Twinstripe Vigero | Vigero ZX, muscle car |
| Gunrunner Kamacho | Kamacho, SUV | Vanessa's Growler | Growler, sports car |
| Highwayman Sanchez | Sanchez, bike | Yago's Elegy | '90 Elegy, coupe |

<p align="center"><img src="assets/screens/garage-standout-vehicles.png" alt="Standout vehicles under Edition &amp; Special: 54 vehicles with a search and a garage and spot picker, and photo cards for the '95 Cheetah (CLB Promo), '97 Penumbra FF (Snapmatic), Ahol Blista, Andrew Node's Thrax, Bareback Cypher, Black Moth Kamacho, Bloodbath Phoenix, Bourbon Windsor, Burnished Alvino and Charred Toros" width="88%"></p>

### Edition cars and special vehicles

The three **edition cars** go in as the game writes them, waiting for delivery or delivered, together with their
garage: the GTA+ **'90 Elegy** (Crosstown Garage, with Experimental on), the Ultimate Edition **'67 Dominator Buggy**
(Paradise Garage) and the Vintage Vice City Pack **'55 Stanier** (Port Gellhorn Station Garage). The game hands an
edition car only to a copy of GTA VI that has that edition: on a Standard Edition save the garage opened with no car in
it. Edition cars are not tested on a PS5 yet.

<p align="center"><img src="assets/screens/garage-edition-cars.png" alt="Edition cars under Edition &amp; Special: the '67 Dominator Buggy (Ultimate Edition, Paradise Garage), the '90 Elegy (GTA+, Crosstown Garage) and the '55 Stanier (Vintage Vice City Pack, Port Gellhorn Station Garage), each marked In this save" width="88%"></p>

The **special vehicles** are military, emergency and service vehicles the story gives no way to own: the **Rhino
Tank**, the **Brigade**, the **'20 Marshall** and the **'92 Patriot**, all four tested on a PS5 (call them with the
phone's vehicle app; the first three are too big to drive out of a garage), and the Pumper and the '99 Stockade, not
tested on a PS5 yet. The Patriot was added with a donor record into a garage spot on a PS5 Pro (6 Dec 2026), called with
the phone's vehicle app, delivered and working, and kept its custom plate across a game save; nothing more than that is
tested.

### Mod shop for every car (experimental)

The **Mod shop** tab shows every car parked in your garages, every car you are adding, and any model from Add a car or
Edition & Special to try on, in 3D in a showroom. Each slot lists the game's own parts for that model, one part per
slot: livery, front and rear bumper, splitter, skirts, spoiler, diffuser, hood, intakes, exhaust, roof, roof rack, rims
and the rest that model has. A swap shows on the car at once, Undo puts it back, and saving writes each part into the
car's record the way the game writes a mod-shop purchase. A part without a 3D model yet is still fitted, and the slot
says so. Paint and window tint are shown only, not written. You can look at everything with Experimental off; writing
mods needs the Experimental switch at the top of the Garage tab, and is not tested on a PS5 yet.

<p align="center"><img src="assets/screens/garage-mod-shop.gif" alt="The Mod shop on a Chavos XS: a new front bumper, a roof rack, different rims and a blue paint shown on the car at once, each slot marked Will be changed, the car turned to the side and back, then Undo changes to this car" width="88%"></p>

**Parts from other cars** (1.55.0, experimental, not tested on a PS5 yet; keep a backup of your save). Under the Mod
shop's parts, pick any other car of the game and fit one of its bumpers, spoilers, rims, liveries and other parts on a
car parked in your garages, shown on the car in 3D. Every part says plainly how likely it is to work: **Fits** (your
car has that slot and the bone the part is mounted on), **May not show** (your car has the slot, but the part's mount
isn't known on it, so the game may leave it off) or **Can't be fitted** (your car has no such slot: refused). A part is
written as the game writes a configuration's part, the word in the car's record in place of the slot's old part, and
read back; never a tracker, and only in the visible part slots the Mod shop already edits. A slot goes back with the
Mod shop's own parts or Stock.

### Liveries

A car's **livery** is one more Mod shop slot, with the liveries the game has for that model (24 on the '72 Tulip, two
on the Chavos XS) and Stock. It is written like any other part, so it is experimental and not tested on a PS5 yet. The
Police & emergency preview also lets you look at a police car's liveries, such as the City of Capri markings above; that
picker is for looking only.

### Plates and trackers

Every car shows the plate its record holds, and **Customize** changes the plate of a car parked in your garages
(tested on a PS5; a placeholder plate or a street-form record is experimental). A record can also carry one of the
game's 923 `plate_text` part words, each standing for a fixed plate string (`8ef0e7d4` is `BN8  21X`); the game shows
that word's plate and writes it back over the plate bytes, and the garage list shows the word as `plateWord`. Tested
on a PS5 Pro (system software 14.40.00.05) on 6 Dec 2026: before the fix, cars whose record held such a word (a
Comet S2 `8ef0e7d4` "BN8  21X", a Brigade `8cb3fb2d` "ID9  16C", a Bison 1800 `99bdf265` "CM3  14L") showed the
word's plate and the game wrote it back over the plate bytes, while 8 cars without the word kept the custom plate. With
the word dropped, a parked Comet S2 showed GT3 RSS when called with the phone and the game's own re-save kept
"GT3  RSS" with no plate word; a Comet S2 configuration look added with a plate (word dropped) and a car carried over
with a plate kept theirs too. 20 of the 56 donor records carry such a word (the Banshee `e725da1f`, for one), and so
do the '88 Comet widebody looks (`8cb3fb2d`). So whenever Save Garage writes a plate you chose (an in-place edit, or
an add or replacement with a plate: donor, stock, standout, configuration-look and police builds) it takes that word
out of the car's record; an add without a plate keeps the build's word, as before. Cars Save Garage adds have no
tracker, and
**Remove tracker** takes one out of a parked car that has one, which a PS5 test showed lets a mod shop take the car.

## Other platforms (experimental)

Save Garage also opens GTA VI story saves from an **Xbox Series**, **VIctory** and **Whiplash**, edits them in every
section above, and writes them back as files in their own format. The rest hasn't been tested on those platforms yet, so
the app marks it "Experimental, not tested yet". An Xbox save goes one way here: Save Garage reads and writes the
Xbox format, but has no Xbox cloud connection, so the edited files go back to the console with the tool you use to copy
saves.

- **Open a save file** (on the Connect, Download and Edit steps, under "Open a save on this computer") takes a decrypted
  PS5 save, an Xbox cloud save download (its folder), an Xbox "Save Game Data" file, a VIctory save or the zip that
  F1, then EXPORT SAVE makes, or a Whiplash save or a backup of the game's `7952987A` folder: a file, a folder or a zip.
  It says which platform the save is from, and asks when the file alone can't tell. A decrypted save from the
  GarlicSaves website, which adds thousands of zero bytes after the save, opens too: Save Garage trims them back to what
  the game writes.
- **The key file:** these saves are encrypted by the game, and Save Garage doesn't include the values that unlock them.
  It reads them from `gta6_save_tool.py` in alfizari's [GTA-6-Save-decrypt](https://github.com/alfizari/GTA-6-Save-decrypt)
  and checks them against a fingerprint; nothing in the file is run, and only the values are kept. Click **Download the
  key file** (that one file, from GitHub, only when you click) or **Load the file myself**.
- **Back to each platform:** for VIctory, an import zip that keeps your other saves and your profile (put it in
  VIctory's Saves folder, then F1, then IMPORT SAVE); for Whiplash, your backup with the save in it, to put in place of
  the `7952987A` folder with the game closed (Whiplash has no published import; a build with F1, then IMPORT SAVE, takes
  the VIctory zip); or just the slot's folder, for either. For an Xbox, the edited Save Game Data and Save Game Header
  files, for PC builds, or for a tool that copies saves onto the console. In the Mac
  desktop app up to 1.53.1 these downloads do nothing: see [Troubleshooting](#troubleshooting) for the way round it.

## Before you start

- A PS5 with GTA VI (PPSA01547, PPSA38500 or PPSA29660), with **Garlic SaveMgr** running on it.
- A Windows 10 or 11 PC, a Mac, or a Linux computer on the **same home network** as the PS5.
- The key file, which unlocks the game's saves: Save Garage downloads it from GitHub only when you ask (see
  [Other platforms](#other-platforms-experimental)).

## How to use it

The same steps with pictures, and a fix for every error message, are in the
[guide on savegarage.dev](https://savegarage.dev/guide).

1. **Download and start Save Garage** from [Releases](https://github.com/NotHGM/save-garage/releases/latest). The web-based downloads open the editor
   in your browser at `http://127.0.0.1:7283`; keep the small Save Garage window open while you use it. The desktop
   apps open it in their own window.
   - **Windows (web-based):** unzip `SaveGarage-…-windows-x64.zip` and double-click **Start Save Garage.bat**.
     Everything it needs is inside the folder. If SmartScreen appears, click More info, then Run anyway. When Windows
     Firewall asks about Python, allow it on private networks: the PS5 needs to reach your PC.
   - **Mac (web-based):** unzip `SaveGarage-…-macos.zip` and double-click **Start Save Garage.command**. The first
     time, macOS blocks it: open System Settings, then Privacy & Security, and click Open Anyway (on macOS 14 and older,
     right-click it and choose Open instead). It needs Python 3.9 or newer
     ([python.org](https://www.python.org/downloads/macos/)) and sets itself up on the first start. Allow access to
     devices on your local network when asked.
   - **Linux:** unpack `SaveGarage-…-linux-x64.tar.gz` and run `./SaveGarage --open`. See [Linux notes](#linux-notes).
   - **Windows desktop app:** run `SaveGarage-…-windows-x64-setup.exe`. It installs Save Garage for your Windows
     account only, without administrator rights. If SmartScreen appears, click More info, then Run anyway. When Windows
     Firewall asks, allow it on private networks: the PS5 needs to reach your PC.
   - **Mac desktop app:** open `SaveGarage-…-macos.dmg` and drag Save Garage into your Applications folder. It is
     notarised by Apple, so the first time macOS only asks whether to open it, and it brings its own Python. Allow
     access to devices on your local network when asked.
2. **Connect.** Click Find my PS5: Save Garage looks for Garlic SaveMgr on your network. If it isn't found, type
   the address Garlic SaveMgr shows (your PS5's IP address, on port 8082) and click Use this address.
3. **Download.** In GTA VI, save your game and go back to the PS5 home screen. Click Download save. Save Garage asks
   Garlic SaveMgr for each of your GTA VI saves; if more than one account on the PS5 has one, pick the account first.
4. **Edit.** Pick a save (the autosave is what Continue loads), change what you want and click Save edits.
   Each save keeps its own values, and the game starts on the autosave. To have the same edits in other saves,
   click **Copy to other saves**, tick them and click Copy edits, then save them all in one go. Each edit goes
   to the same thing in each save, up to what that save allows.
5. **Send back.** Close GTA VI on the PS5, then click Send saves to PS5. Save Garage mounts each edited save through
   Garlic SaveMgr, writes the edited container and lets the console finalize it. Saves you didn't change stay as they are.

<p align="center"><img src="assets/screens/connect.png" alt="Step 1, Connect: find your PS5 on the home network, and what you can change" width="49%">&nbsp;<img src="assets/screens/send-back.png" alt="Step 6, Send back: what is being sent and every save that goes back" width="49%"></p>

Start small: change a couple of things, send the save back and check it loads before you change more. If a save
won't load, delete it on the PS5, click **Put the originals back** and send again.

## What leaves your computer

Your save is encrypted by the game. Save Garage decrypts and re-encrypts it **on your own computer**, using the key
file (the same one the editor uses to read the game's values); nothing about your save leaves this computer. The only
network traffic is to the PS5: Garlic SaveMgr, over your home network.

Nothing else is uploaded. The editor runs only on your computer, and by default only your computer can open it.
Originals and backups stay in `%LOCALAPPDATA%\SaveGarage` on Windows, `~/Library/Application Support/SaveGarage`
on a Mac, `~/.local/share/SaveGarage` with the Linux build, and the `data` folder when you run from source.

**3D models.** From 1.51.0, every 3D view (View in 3D, the Wardrobe's 3D outfit editor and Saved outfits, the
Garage's 3D editor, the Teleport map's city models) uses Save Garage's own 3D models, exported from the game's files and
hosted at `https://savegarage.dev/assets3d/`, never bundled with the app. When you open one, the page asks
savegarage.dev for that model; the request carries nothing about you or your saves, and nothing is kept on disk beyond
your browser's own cache. No other site is asked for anything: Save Garage no longer fetches models from GTA VI
Explorer (six.mics.dev). An item without a model is marked "No 3D model yet". For testing only, `config.json` can point
the page at another copy (`"models3d": {"assetsBase": "https://host/folder/"}`, or `""` to turn 3D off); there is no
setting in the page.

From version 1.30.0, Save Garage also asks GitHub whether a new version is out (see [Updates](#updates)). That request
carries nothing about you, your PS5 or your saves.
If you click Download the key file (for saves from other platforms), it downloads that one file from GitHub; that request
carries nothing about you or your saves either.


## The PS5 connection: Garlic SaveMgr

Save Garage talks to **[Garlic SaveMgr](https://github.com/earthonion/garlic-savemgr)**, a save manager that runs on
your PS5 and serves its saves over HTTP on port 8082. You install it on the console, as its README says; there is
nothing else to install, no sign-in and no pairing.

1. Start Garlic SaveMgr on the PS5 and note the address it shows (`http://<your PS5's IP>:8082`).
2. On the Connect step, click **Find my PS5**. Save Garage sweeps your networks for the service; if it can't find it,
   type the address and click **Use this address**.
3. The top of the page shows the console as connected while Garlic SaveMgr answers.

Save Garage remembers the console it used last in its data folder. The address is kept in `config.json` as
`"garlicMgr"`; no account, key or password is stored.

## Updates

From version 1.30.0, Save Garage keeps itself up to date. When it starts, and every 6 hours while it runs, it asks
GitHub for the latest release. When there is a newer version, it downloads it in the background, checks it (below) and
installs it the next time you start Save Garage. **Restart now**, at the bottom of the page, does that straight away;
it can't be used while a download, an edit or a send is running. The page then reloads itself on the new version and
keeps the edits you haven't saved yet. If the new version doesn't start within 90 seconds,
or stops before it does, Save Garage puts the old version back by itself and stays on it. The previous version is kept:
in `SaveGarage/.update/previous` on Windows and macOS, and next to the folder with the Linux build (`.SaveGarage.previous`
for a folder called `SaveGarage`). The bottom of the page says what is happening and links to the release notes.

From 1.49.0, a new version also comes up in a window with its release notes: **Update and restart** installs it
straight away, **Later** asks again the next time you start Save Garage, and **Skip this version** leaves that version
alone (no reminder, and it isn't downloaded or installed on its own) until a newer one is out. The version button at
the top of the page shows the version you have and checks for updates. A copy that can't update itself (below) offers
the download page instead.

**What it contacts.** `api.github.com`, for the latest release of this project, and `github.com` for that release's
files (GitHub passes downloads on to its file servers, such as `release-assets.githubusercontent.com`). The requests
carry no account, token or cookie, and nothing about you, your PS5 or your saves: just a fixed User-Agent,
`SaveGarage-update-check (+https://github.com/NotHGM/save-garage)`. GitHub sees your IP address, as it would for any
web page. They go through the same proxy as the rest of Save Garage. A download only happens when there is a new version.

**How to turn it off.** Untick **Update automatically** at the bottom of the page. Save Garage then contacts GitHub only
when you click **Check for updates**, and only tells you that a new version is out; an update it had already downloaded
is dropped and not installed. It downloads a new version only when you click **Update and restart**, with the same checks.
The setting is saved as `"autoUpdate": false` in `config.json` in the data folder above (a skipped version as
`"skipVersion"`).

**How the signing protects you.** Every release from 1.30.0 on comes with `SHA256SUMS.txt`, the SHA-256 of each
download, and `SHA256SUMS.txt.sig`, an Ed25519 signature of that list, made with a key that only the maintainer holds
and that never leaves their computer. Save Garage has the public half built in, and it installs an update only when:

- the signature matches that key;
- the download's SHA-256 matches the signed list, and every file the list names carries the new version number;
- the version is newer than yours (it never goes back, so an old release can't be passed off as a new one), and the
  release is published, not a draft or a prerelease;
- the archive holds only ordinary files inside its `SaveGarage` folder (no links, no `..`, no absolute paths), within
  size limits.

So even someone who took over the GitHub account, GitHub's download servers or your network couldn't make Save Garage
install anything the maintainer didn't sign. A release that fails a check is not installed, and the page says why.
You can check a release yourself with OpenSSL 3: save this public key as `savegarage-release.pem` (its fingerprint, the
SHA-256 of the 32 key bytes, is `869f51ec785be3965a30092c9f9efab9a553096f3d6e95ed585ab691ab325e0a`)

```text
-----BEGIN PUBLIC KEY-----
MCowBQYDK2VwAyEAbwv7xvlWMCQqZ/VVnNwiVN4Mx19Ss4UHWyHVbp6LP1E=
-----END PUBLIC KEY-----
```

and run, in the folder with the downloads:

```sh
openssl pkeyutl -verify -pubin -inkey savegarage-release.pem -rawin -in SHA256SUMS.txt -sigfile SHA256SUMS.txt.sig
sha256sum -c --ignore-missing SHA256SUMS.txt
```

**What it updates.** The Windows and macOS downloads (the app files and launchers in the `SaveGarage` folder; files of
your own there are left alone) and the Linux build (the whole folder, so only a folder that holds nothing but the
download's files). If a new version needs a different Python than the one in your Windows folder, or other Python
packages on a Mac, the page says a new version is out, with a link, and you download that one yourself. When you run
Save Garage from a git checkout, or from any folder that isn't laid out like a download (or that it can't write to), it
never changes a file and only tells you a new version is out. It doesn't install, or put anything back, while another
copy of Save Garage is running. What it did is logged in `update/update.log` in the data folder. An update or a
rollback changes only the app's own folder and its working files in `update` in the data folder, never your saves,
backups.

## Good to know

- **Money is capped by the game.** Each account holds money in boxes of a fixed size. Family Savings gets the larger
  boxes the game itself uses for savings goals. The bank stays within its own boxes, because shops only spend money
  from those: versions before 1.24.0 put extra money in Family Savings boxes under the bank, which BuckMe showed but
  shops couldn't spend (issue #3). Editing the bank again, or **Make it spendable** on the Money tab, moves it back.
  Those boxes also raise BuckMe's limit by up to $1,900,000, even when empty, because the game counts every box under
  the account (issue #19). Since 1.33.1 the Money tab says so, and **Fix the BuckMe limit** takes them out of the bank
  so the limit is the game's own again (**Make it spendable** does that too). Not tested on a PS5 yet.
  Past its boxes, the bank can also take $85,000 stacks under its $85,000 box, which BuckMe shows in the balance.
  Versions 1.26.0 to 1.30.0 put anything past the boxes in such stacks, but they may not be spendable: a player on
  1.30.0 with about $2,000,000 in the bank couldn't make a $150,000 phone payment (issue #8). Since 1.30.1 the stacks
  are an experimental option on the Money tab, off by default, until a PS5 shows the game spends them. Since 1.32.1
  Save Garage adds at most 100 stacks ($8,500,000 on top of the boxes): a player who filled the bank to $273,630,000,
  3,218 stacks, found the game nearly froze whenever it paid, until the bank went back to its own boxes (issue #21).
  Each stack also takes one inventory slot, and Save Garage always leaves 300 free. An early save, before the story
  gives the bank its $85,000 box, has no stacks. A bank already past its boxes shows how much of it is in stacks, and
  **Make it spendable** sets it to what its boxes hold, emptying the stacks; that also fixes a save with thousands of
  them. Cash stays at the $20,000 wallet.
- **A balance of 0 can't be edited.** The game doesn't store it. Get a little money in the game, save and download again.
- **Only ammo you carry is listed.** Pick some up in the game first to add a new type.
- **Adding guns works like buying them.** A gun is built row for row the way the game wrote guns that were bought in a save:
  the weapon, its standard kit and default parts, and its place in the list of weapons a character has owned. Only
  guns the game wrote with nothing but their default parts in a save Save Garage was built from are offered: 15 for
  Lucia plus the grenade and sticky bomb, and 16 for Jason. The others were only ever seen with bought mods or mission
  kits, so they aren't offered yet: the assault, battle, carbine and special rifles, the GPMG and combat MG, the .50,
  military and polymer pistols, the civilian, long and magnum revolvers, the pump-action shotgun and the short
  shotguns, the micro and tactical SMGs and the short compact SMG, both sniper rifles, the carbine, hunting and
  sporting tactical rifles, both bats, and Lucia's civilian pistol. Guns come without ammo (buy or pick some up, then
  refill it on the Ammo tab); the grenade and sticky bomb come with 5 and 4. A gun the compendium doesn't list yet is
  added to it too, as the game does, which can raise STANDARD ISSUE WEAPONS and the 100% figure. Nothing a character
  has is changed, each gun takes a few inventory slots (300 are always left free), and an inventory that already
  breaks one of the game's rules is left alone. Tested on a PS5: the guns show up in the loadout, as guns you buy do.
- **More guns (experimental).** Under **More guns**, guns whose default parts come from game-written saves, or (since
  1.51.0) from the game's own item data. The Hillinger M306 TMR (the m14ebr model) is one: the game sells it in the gun
  shop, and Save Garage gives it the shop's default kit and its 10 parts, not the Black Eagle Import finish, which is
  an award. Not tested on a PS5 yet.
- **Finishes, extra parts and discovery (experimental).** Guns a character has can be given every finish (camo or kit)
  and every extra part the reference saves show for that gun, and the weapons compendium can be filled in with every
  weapon and finish those saves list as discovered. Marking them as discovered only ticks them off in the compendium
  (the Completion tab counts it); it doesn't give them to anyone, so turn on the finishes switch to own them. The data (`engine/gunvariants.py`, hashes only) comes from decrypted
  game saves through `scripts/gen_gunvariants.py`: about 90 finishes seen under guns, 40 more that the game's text names but
  no save shows (a separate switch), about 300 extra parts, and recipes for 23 more guns (some as the one-finish shape the
  game writes for a gun the story gives you, some as a bare weapon row). Written only where the layout matches and read back
  and checked; not tested on a PS5 yet.
- **Weapon variants can be equipped (1.44.1).** A weapon variant (an edition, character or reward kit such as Donnie's
  H&L .38 or DWNPLY's K17) needs two things in the save: its row under the gun, and its state in the game's unlock
  lists. Version 1.44.0 and earlier wrote only the row, so an added variant showed under Progress > Weapons > Variants
  but the weapon locker wouldn't equip it. Now, whenever the Wardrobe and gear section or the Ammo tab's armory adds a
  variant, Save Garage also sets its state to 15, the state the game gives every variant you own (in all of our own
  game-written saves, every owned variant is at 15 and no variant nobody owns is). It only ever raises a state, and only
  for variants a character owns; guns, base kits, parts, camos and metal finishes keep the state the game gave them,
  because for those the state doesn't follow ownership. For a save edited by an older version, **Make added weapon
  variants equippable** in Wardrobe and gear fixes the variants already there; any new Wardrobe and gear or armory edit
  fixes them too. Necrul found the cause and confirmed the fix on a PS5: his two added variants, at state 0, became
  equippable at 15.
- **Owned garments the wardrobe hid are shown.** A garment can be in the same unlock lists, and at state 0 the game
  doesn't show it even when the character owns it. Whenever Save Garage adds clothing it now gives an owned garment at
  0 the state the game writes when it hands one out, 15; for a save edited by an older version, the same Wardrobe and
  gear button does it (**Show owned garments in the wardrobe**). In our own played saves no owned garment is ever at
  0. Thanks to Flailes (pull request #100), whose PS5 kept the change for 138 garments; that they then show in the
  wardrobe isn't confirmed yet.
- **Consumables go up to the most the game has been seen to save.** The save keeps no limit for them, so Save Garage
  writes the highest amounts the game wrote itself, never more: 3 Adrenaline, 5 Zombix, 40 cigarettes (two packs) and
  3 Macizo Cigars, the same for both characters in our own game saves, from the earliest on, and in two finished saves
  from other consoles; since 1.43.7 also 2 Driip Vapes, 1 Joint and 5 of each Manifestick, the most a game save has
  shown. Food and drinks are kept at the safehouse, not carried. Thanks to Cy9oz for asking (issues #44 and #84).
- **Cheats: all 62 story cheats.** Since 1.36.0 the Completion tab unlocks GTA VI's story cheats the way the game
  does when you meet a cheat's condition: it marks each one in the save's unlock list and completes its tracker
  (61 from EizoVoid's mapping, tested by its author on a PS5; the 62nd, Super Jump, uses `0x5469bc9c` from Rockstar's
  `unlock_cheat_player_jump_super` JOAAT pattern and hasn't been tested on a PS5 yet). Using a cheat in the game turns
  off trophies and saving for that session.
- **The map reveal covers all 889 regions.** The 52 named regions and 837 smaller areas: 670 found in our own game
  saves and 167 more from two game-written saves that reveal the whole map (thanks to slaysohard on Discord for the
  save). Regions are only ever added, and none the save already has is changed. Tested on our PS5: the whole map shows
  as explored.
- **Skills, Lucia's criminal profile and the relationship are experimental.** No save the game wrote has more
  than 60 in a skill; 99 is what the save format allows and is reported working in the game. Skills and the special meter are
  only ever raised. The criminal profile is the game's temperament score (Professional, Hardened, Violent, Psycho,
  Irredeemable), and a higher score is better: in someasshole's PS5 tests +4 showed as Professional and -24.2 to -27 as
  Hardened, so the World tab offers those two (+4 and -25, where a new game starts Lucia). Where the other three begin
  isn't known yet. Tested on a PS5: Jason set to Professional showed as Professional. Lucia set to Professional still
  showed as Irredeemable. Her profile's level (the breaking points the game warns of) was 3: at 3 the game says the
  profile is irredeemable for good, and a new score alone doesn't change it. Since 1.51.0 **Override the hold**
  (experimental, not tested on a PS5) sets that level back to 0, as in every save that never broke, and the score to
  the profile picked (Professional if none). A vest gets its
  full armour (150) only when the character owns one and has no armour. The game keeps a vest's armour while it is off and
  shows armour only while the vest is worn; tested on a PS5: with the vest put on at a wardrobe, the armour shows.
  **Wear the vest** is experimental: it puts the vest on in the save (the two marks the game writes for a worn vest -
  EquippedFlags on the wardrobe row and the vest in the outfit worn now) so the armour shows without a wardrobe visit, but
  equipping in the save rather than at a wardrobe isn't PS5-tested yet, so the game may still need a wardrobe visit once.
  **Remove body armour** is tested on a PS5: with a character's vests removed, a new vest could be bought and its colour
  picked (issue #95). The game treats the vest as a
  permanent wardrobe item, so its colour can't be changed once you own one. This takes a character's vests out of the
  save, the one in the wardrobe (worn or not) and the up to three spares in the locker, clears the armour kept for them
  and takes a worn vest out of the outfit on now, leaving the character as the game's own saves from before the first
  vest have it. Then buy a new vest in the game and pick its colour. Everything else stays byte for byte, the result is
  checked before it is kept, and running it again changes nothing. Whether the game then sells a new vest with a colour
  choice is the part still to be confirmed on a PS5.
  The relationship can be changed only when
  the story hasn't locked it, and only within the limits it sets. None of the others has been tested on a PS5 yet.
- **Strength, cardio and focus levels are experimental.** The game keeps each level twice, in the stats and in the
  character's physique record, and the copy in the stats alone doesn't last: the game reads the other one when the save
  loads (found by ShujiJaeger, HelloMoon-1/save-garage#4). Save Garage sets both, and a level it changes starts from
  the beginning of that level. Jason's strength stops at level 4: a level 5 written into the save was reported stuck
  in the game, so his last level comes from the gym, and the World tab can fix a save already holding it. Not tested
  on a PS5 yet.
- **The four bars (health, stamina, melee and focus capacity) were checked on a PS5.** Each is kept in four places (two
  attribute slots, plus the stats' points and rank); Save Garage sets all four to the same value, up to 100. A save
  edited to 100 kept those values after the game loaded it and wrote it back. This changes the length of the bar, not
  the level above and not the special meter, which the game rewrites when it saves.
- **Turn off PS Plus auto-sync for GTA VI** while you test an edited save, so it can't replace your cloud backup.
- **Back up the original save, not the edited one.** Save Garage keeps the original on your computer, and you can upload
  it to PS Plus cloud storage before you delete it on the PS5. Don't rely on a cloud copy of an edited save for now: one
  player's edited save failed to download back from the cloud with CE-100028-1 ("not enough free space"), while the
  original was fine. From 1.50.0 Save Garage checks that each image it encrypts is the size its param.sfo declares,
  repairs the one known mismatch, and warns about any other (the save still loads on the PS5; keep the original as
  your backup). Thanks to someasshole, who found that rebuilt saves bigger than their param.sfo declares fail this
  way. A cloud round trip with this check is not tested on a PS5 yet.
- **A cloud copy that won't download (CE-100028-1) after older send-backs:** on the Send step, **Check my saves for
  cloud problems** looks at every save of a fresh download and flags the ones an older send-back left behind: a save
  stored uncompressed or with spare room (sent back before 1.49.0), or an image its param.sfo doesn't declare. One
  click re-packs just those saves, unchanged, with the 1.49.0 and 1.50.0 fixes; send back as usual, then upload to PS
  Plus again. You don't need to delete those saves. Not tested on a PS5 yet.
- **Trophies can't be written by a save editor.** Spending money you added still unlocks money trophies the normal way.
  Trophy-hunting sites such as PSNProfiles may flag trophies earned with a save editor.
- **Online play isn't affected.** Save Garage edits story-mode saves only.

## Troubleshooting

Save Garage has these answers built in, offline and in every language it has: click **Help** at the top of the page.

More answers, named after the exact messages the app shows, are in the
[guide's troubleshooting](https://savegarage.dev/guide#troubleshooting) and the [FAQ](https://savegarage.dev/faq).

| Problem | Fix |
|---|---|
| Find my PS5 finds nothing | Check that **Garlic SaveMgr** is running on the PS5 and shows an address. The PS5 and this computer must be on the same home network: no guest Wi-Fi, no VPN on the computer, no client isolation on the router. If it still isn't found, type the address it shows, such as `http://192.168.1.50:8082`. |
| The typed address isn't accepted | Use the whole address Garlic SaveMgr shows, including `http://` and the port (`8082`). A firewall on this computer must let it reach the PS5 on your home network. |
| A download says some saves couldn't be read | The console's copy of one save may be damaged. Save Garage leaves that save out and the others can be edited; downloading again later usually reads it. |

| The send-back finished but the edits aren't in the game | Most often the edited save was the Autosave: the game writes it over as soon as it saves again, so loading any other save first loses the edits. Start the game with **Continue** and load nothing else first, or better, save to a manual slot in the game, download again and edit that save, then load it from **Load Game**. From 1.52.0 an edited save is dated when you saved it, so the game lists it as the newest save. Turn off PS Plus auto-sync for GTA VI, which can put the older cloud copy back. |
| The page can't reach the PS5 | Check that Garlic SaveMgr is running on the console and that both are on the same home network. |
| A download stops with "The PS5 didn't answer" | Check that Garlic SaveMgr is still running on the PS5 and that the PS5 is on the home screen. Then click Download save again. |
| The page says the PS5 isn't connected | Save Garage checks the address it remembers; if Garlic SaveMgr stopped, start it again, then click Find my PS5 or type its new address. |

| The bottom of the page says "Update failed" | Nothing changed: Save Garage stays on the version you have. A download that didn't finish or failed a check is tried again at the next check (or click Check for updates); a version that didn't start isn't tried again. You can always download the new version yourself from [Releases](https://github.com/NotHGM/save-garage/releases/latest). `update/update.log` in the data folder says what happened. |
| Mac desktop app: **Download the Xbox files**, **Export the file** or another download does nothing | Up to 1.53.1, the Mac app's window didn't hand downloads to macOS (the browser version and the Windows app are fine). The next version of the Mac app fixes it, saving each file straight to **Downloads**. Until then: click **Save edits**, choose **View**, then **Open in Browser** (Shift-Command-O), keep the app open, and click the download again in the browser, which saves it to **Downloads**. Save Garage also keeps the last 12 exports, the Xbox zip included, in `~/Library/Application Support/SaveGarage/platform/exports/`, one folder each: the file is called `file`, and `info.json` holds its real name (such as `SARC0001-xbox.zip`). **Help**, then **Open the Data Folder** in the app opens that folder. |
| The Linux `SaveGarage` folder is gone after a power cut during an update | Rename `.SaveGarage.backup` (named after your folder), next to where it was, back to `SaveGarage`. |

## Linux notes

With the Linux build, or when you run from source (below), nothing special is needed for the PS5: Save Garage only
makes outgoing HTTP requests to Garlic SaveMgr, on port 8082. If a firewall is on, it must allow those connections.

## Run from source

Python 3.10 or newer and `curl` are required.

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt          # Windows: .venv\Scripts\pip install -r requirements.txt
.venv/bin/python engine/main.py --open             # Windows: .venv\Scripts\python engine\main.py --open
```

Options: `--port N` (default 7283), `--host ADDRESS`, `--allow NETWORKS`, `--no-browser`.

The editor page is a React app served from `ui/` as plain ES modules: there is no Node or npm build step. React and htm
are vendored there; see [ui/README.md](ui/README.md) for the screen structure.

`SAVEGARAGE_GARLICMGR` sets the console's address at startup (`http://<ip>:8082`), as typing it on the Connect step
does.

A git checkout never updates itself: it only shows at the bottom of the page when a new version is out.

**As a native app (Tauri).** `src-tauri/` holds a [Tauri 2](https://tauri.app) shell: a native window, no browser and no
terminal. It runs the same engine as a sidecar on a free loopback port, so every feature is the same.
`cd src-tauri && cargo run` starts it from the checkout (with Python, until the sidecar is built);
`scripts/build_engine_windows.bat` (or `build_engine_unix.sh`) builds that sidecar, and `cargo tauri build` makes the
installers. See [docs/TAURI.md](docs/TAURI.md).

Release files are built on Linux with [`scripts/package_release.sh`](scripts/package_release.sh): a portable Windows
folder with the official embeddable Python, a Mac launcher, and a self-contained Linux build, plus `SHA256SUMS.txt`.
Each holds a `build.json` that tells the updater what kind of build it is. [`scripts/sign_release.py`](scripts/sign_release.py)
signs `SHA256SUMS.txt` with the release key and checks the signature the way the app does.
`scripts/build_windows.bat` and `scripts/build_macos.sh` make single-folder builds with PyInstaller on those systems.

## Related

- [savegarage.dev](https://savegarage.dev): the website, with the [step-by-step guide](https://savegarage.dev/guide),
  [answers to common questions](https://savegarage.dev/faq),
  [what's safe and how to check a download](https://savegarage.dev/safety) and the
  [changelog](https://savegarage.dev/changelog).
- [GTA 6 hash database](https://github.com/NotHGM/gta6-hash-database): every name Save Garage has decoded (stats, items,
  vehicles, missions, save keys) with the evidence for each, plus 2.41 million GTA VI hashes from the community's name
  lists, as searchable text tables.

## Community

Save Garage has an official Discord: a place to ask for help, share saves and findings, and hear about new releases.
Everyone's welcome — **[discord.gg/7EMQKtMX48](https://discord.gg/7EMQKtMX48)**.

## Support, contributing and citing

- **Tips:** Save Garage is free and stays free. If it saved you hours, you can support its development with a tip on
  [savegarage.dev/support](https://savegarage.dev/support).
- **Problems and ideas:** open an [issue](https://github.com/NotHGM/save-garage/issues/new/choose); the form asks for what helps. Never attach a save
  file: it contains your PlayStation account ID. Security or privacy problems go privately, as
  [SECURITY.md](SECURITY.md) explains.
- **Pull requests:** one small topic each, story mode only, with the full test results, a console test (or a plain
  "not tested on a console") for anything written to a save, and the AI tools used, if any.
  [CONTRIBUTING.md](CONTRIBUTING.md) has the rules and says whether pull requests are open right now, and the template
  has the checklist.
- **Nobody from Save Garage will ask you to paste a command or run a script.** Comments that do are malware: don't run
  them, and report them.
- **Citing:** if you use Save Garage or its findings about the save format in your own work, cite it from
  [CITATION.cff](CITATION.cff) (GitHub's "Cite this repository" button gives APA and BibTeX).

## Credits and licence

### Built on

| Project | By | Licence | What Save Garage uses |
|---|---|---|---|
| **[gta6-save-editor](https://github.com/CoreyLyu76/gta6-save-editor)** | [CoreyLyu76](https://github.com/CoreyLyu76) | GPL-3.0 | Save Garage started from it: the local service, the money editor and the GarlicSaves client. |
| **[Garlic SaveMgr](https://github.com/earthonion/garlic-savemgr)** | [earthonion](https://github.com/earthonion) | GPL-3.0 | The save manager Save Garage talks to on the PS5, and the HTTP API it uses. Save Garage's PS5 Data Transfer code and signs in to GarlicSaves the way it does. |
| **[GTA-VI-61-CheatCodes-Unlocker](https://github.com/Eizovoid/GTA-VI-61-CheatCodes-Unlocker)** | [EizoVoid](https://github.com/Eizovoid) | GPL-3.0 | Save Garage unlocks the 61 story cheats with its list of where the save keeps each one. |
| **[gta6-ps5-to-victory](https://github.com/Noamb15/gta6-ps5-to-victory)** | [Noamb15](https://github.com/Noamb15) | MIT | Save Garage reads and writes the game's save container with code ported from it, for saves from an Xbox, VIctory and Whiplash. |

The app also links to **[xbox-cloud-save-downloader](https://github.com/ardax12/xbox-cloud-save-downloader)** by
[ardax12](https://github.com/ardax12) (MIT), without including it.

### Contributors

| Contributor | What they did | Pull requests and issues |
|---|---|---|
| **[bacedgod](https://github.com/bacedgod)** | The export for Garlic Manager on a jailbroken PS5, and the first Xbox save loaded on a PS5. | [#109](https://github.com/NotHGM/save-garage/pull/109) |
| **[HelloMoon-1](https://github.com/HelloMoon-1)** | PS5 Pro send-back support, the PS5 menu names in every language, troubleshooting for players in China, safer send-backs, reusing a download, saves on this computer, the transfer diagnostic, the save-padding fix, and the plate and spot-picker ideas. | [#10](https://github.com/NotHGM/save-garage/pull/10), [#14](https://github.com/NotHGM/save-garage/pull/14), [#18](https://github.com/NotHGM/save-garage/pull/18), [#23](https://github.com/NotHGM/save-garage/pull/23), [#35](https://github.com/NotHGM/save-garage/pull/35), [#31](https://github.com/NotHGM/save-garage/issues/31), [#32](https://github.com/NotHGM/save-garage/pull/32), [#33](https://github.com/NotHGM/save-garage/pull/33), [#34](https://github.com/NotHGM/save-garage/pull/34), [#40](https://github.com/NotHGM/save-garage/pull/40), [#42](https://github.com/NotHGM/save-garage/pull/42), [#41](https://github.com/NotHGM/save-garage/pull/41) |
| **[ImNotTom](https://github.com/ImNotTom)** | The PS5 Pro findings behind the send-back fix. | [#10](https://github.com/NotHGM/save-garage/pull/10) |
| **[LotteWS](https://github.com/LotteWS)** | The experimental Xbox cloud transfer on Windows: downloading GTA VI's cloud saves from an Xbox and sending edited ones back, tested on an Xbox Series X. | [#120](https://github.com/NotHGM/save-garage/pull/120) |
| **[marczukmichal](https://github.com/marczukmichal)** | The Outfit editor, Equip item by hash and the garment notes, seven StateName words (the tucked T-shirts among them) and the black surgical mask's hash. | [#104](https://github.com/NotHGM/save-garage/issues/104), [#105](https://github.com/NotHGM/save-garage/pull/105), [#106](https://github.com/NotHGM/save-garage/pull/106), [#107](https://github.com/NotHGM/save-garage/pull/107) |
| **[NexusRisen](https://github.com/NexusRisen)** | Fixes for cash stats, edit ordering and GarlicSaves outages, the plate idea, and the Wardrobe's tabs, body-slot previews, 3D model links, outfit photos and 18 more weapon pictures. | [#38](https://github.com/NotHGM/save-garage/pull/38), [#118](https://github.com/NotHGM/save-garage/pull/118) |
| **[ShujiJaeger](https://github.com/ShujiJaeger)** | The strength, cardio and focus levels and the capacity bars. | [HelloMoon-1/save-garage#4](https://github.com/HelloMoon-1/save-garage/issues/4), [#22](https://github.com/NotHGM/save-garage/pull/22) |
| **[Tushar49](https://github.com/Tushar49)** | Taking off items the game keeps outside the outfit, from the Outfit editor, and room for 60 garments in one outfit. | [#114](https://github.com/NotHGM/save-garage/pull/114), [#115](https://github.com/NotHGM/save-garage/pull/115) |
| **[Zhiuannnn](https://github.com/Zhiuannnn)** | Handing a GarlicSaves save job that stays queued or times out to the backup service, instead of ending with an internal error. | [#122](https://github.com/NotHGM/save-garage/pull/122) |
| **slaysohard** (on Discord) | The fully unlocked save used to research garages, clothing, properties, the bank tier and the full map. | |

The research, saves, reports and tests behind Save Garage, and where its artwork, fonts and icons come from, are
credited in [CREDITS.md](CREDITS.md).

### Licence

Save Garage, Copyright (C) 2026 NotHGM. It is free software under the [GNU GPL v3](LICENSE), with the additional terms in
[NOTICE](NOTICE) that section 7 of the licence allows. In short, for the parts written by NotHGM:

- a copy or modified version must keep the credit "Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)",
  visible and as it is: the link to this repository may not be removed, shortened or pointed anywhere else;
- a modified version must say clearly that it is modified and not the official Save Garage;
- nobody may use the names "Save Garage" or "NotHGM" to ask for money for anyone else, or point Save Garage's own
  support buttons and links to another payment page;
- a modified version you distribute must use its own name and logo.

A request, not a licence term: if you publish a version based on Save Garage, please keep a link to
[savegarage.dev/support](https://savegarage.dev/support) next to the credit, so people can support the original.

Save Garage is not affiliated with or endorsed by Rockstar Games, Take-Two Interactive or Sony Interactive
Entertainment. Grand Theft Auto and PlayStation are trademarks of their owners. Use it on your own single-player saves.
Editing a save can break it, so keep your backups.
