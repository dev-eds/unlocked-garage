# How to use Unlocked Garage

This is a step-by-step guide to the two things most people want:

1. **load a save from a PS5**, edit it, and **send it back to the PS5**;
2. **save a copy on a PC**, and **make an Xbox-format copy** for an Xbox, VIctory or
   Whiplash setup.

It matches Unlocked Garage 1.0.0 and the React page. The screens are named as
they appear in the app. If a step goes wrong, see [Troubleshooting](#troubleshooting)
at the end, then the app's **Help** tab.

> **Back up first.** Editing a save can break it. Keep the original file or the
> app's backup until the edited save has loaded in the game. Use at your own
> risk; see [TERMS.md](../TERMS.md).

> [!IMPORTANT]
> **The PS5 must be jailbroken** to run Garlic SaveMgr and download or write the
> save. Unlocked Garage cannot do that on a stock console. Xbox, VIctory and
> Whiplash saves can still be opened as files on the PC.

## 1. What you need

- A **jailbroken PS5** with **GTA VI** (PPSA01547, PPSA38500 or PPSA29660) and **Garlic SaveMgr**
  running on it. It is installed from
  [earthonion/garlic-savemgr](https://github.com/earthonion/garlic-savemgr); follow
  that project's README. A stock console cannot run Garlic SaveMgr, so it cannot download or write the save.
- A Windows 10/11 PC, a Mac, or a Linux computer on the **same home network** as
  the PS5.
- Unlocked Garage 1.0.0 or later. Start it from the installer, the portable
  launcher, or `python engine/main.py` from a checkout.
- For saves that are still encrypted (PS5 containers and Xbox saves), the **key
  file**. The app downloads it only when you ask, and keeps only the key values on
  your computer.

The PS5 and the computer must see each other: no guest Wi-Fi, no client
isolation, and no VPN on the computer. Allow Unlocked Garage through the firewall
on **private networks** if Windows asks.

## 2. Load a save from the PS5

### 2.1 Prepare the console

1. Start **Garlic SaveMgr** on the PS5. Note the address it shows, normally
   `http://<PS5-IP>:8082`.
2. In GTA VI, **save to a manual slot** if you can. The Autosave is overwritten by
   the game as soon as it saves again, so edits to it are easy to lose.
3. Close GTA VI and go to the PS5 home screen.
4. Keep Garlic SaveMgr running. If it is not running, use **PLDMGR** on the
   Connect tab (same address, port `8084`) or start it the way its README says.

### 2.2 Connect

1. Open Unlocked Garage and choose the **CONNECT** tab.
2. Click **Find consoles**. The app sweeps the networks this computer is on.
3. If nothing is found, type the address Garlic SaveMgr shows
   (`192.168.1.50:8082`, for example) and click **Connect**. Port `8082` is
   assumed when you leave it out.
4. The **Console** row should say the console's name or address, with a
   "tested" tag. If it says **Not answering**, start Garlic SaveMgr again and
   retry.

### 2.3 Make sure the key file is set up

The game encrypts its saves. On the Connect tab, under **KEY FILE**:

- click **Download the key file** to fetch it from the project the app names, or
- click **Load the file myself** and choose a key file you already have.

The app keeps the values in its data folder, never the file itself. A missing key
shows a clear message and a link to this panel, not a raw error.

### 2.4 Download

1. Choose the **DOWNLOAD** tab.
2. Click **Download**. If the console has more than one GTA VI account or copy,
   pick the one to use.
3. The app reads the Autosave and every manual save of that account and keeps a
   backup of the originals on this computer before anything changes.
4. When the download finishes, the saves are listed. Click **Edit** next to the
   one you want, or **Go to the editor**.

### 2.5 Edit

- Use the tabs on the left: **OVERVIEW**, **MONEY**, **AMMO**, **ITEMS**,
  **WARDROBE**, **GARAGE**, **STATS**, **100%**, **WORLD**, **TELEPORT**,
  **ALL STATS**, **SAVE DATA**, **TROPHIES** and **FIX**.
- Each save keeps its own edits. The **Save to edit** row at the top switches
  between them.
- Changes stay in a draft until you save. Nothing is written to the PS5 yet.
- Start small: change one or two things, send the save back, and check that it
  loads before changing more.

### 2.6 Save the edits

1. Choose the **Upload / Save** tab.
2. The **Changes not saved yet** row shows how many edits are waiting. Click
   **Save edits**.
3. The app applies the edits to the downloaded save, keeps the original in its
   backup folder, and marks the save ready to send.

### 2.7 Send back to the PS5

1. Close GTA VI on the PS5. A game left open, or in rest mode, can write the old
   save over your edits.
2. On **Upload / Save**, under **SEND BACK**, click **Send back**. **Send every
   save unchanged too** writes every save of the download, including ones you did
   not edit.
3. Keep Garlic SaveMgr running until the job says it finished. The app mounts each
   edited save, writes it through Garlic SaveMgr and lets the console finalize it.
4. Start GTA VI. If you edited the Autosave, use **Continue** and load nothing
   else first. For a manual save, open **Load Game** and pick it.
5. If a save will not load, delete it on the PS5, use **Put the original back** on
   **Upload / Save**, and send again.

## 3. Save a copy on the PC

### 3.1 The automatic backups

With a PS5 download open, the app already keeps:

- the **originals** the console sent, byte for byte, in the download's `orig`
  folder;
- the **edited saves** next to the working copies in its `dec` folder.

The data folder is:

| System | Folder |
|---|---|
| Windows (installer, portable app or Tauri) | `%LOCALAPPDATA%\SaveGarage` |
| macOS | `~/Library/Application Support/SaveGarage` |
| Linux | `${XDG_DATA_HOME:-~/.local/share}/SaveGarage` |
| Run from a checkout | `data/` in the project folder |

Inside it, downloads live under `consoles/<console-id>/sessions/<date>/`. Keep
those folders if you want a copy of the download, and copy the file out before
deleting anything.

### 3.2 An explicit copy from the app

On **Upload / Save**, under **SAVE A COPY ON THIS COMPUTER**:

- **Save a PS5 file** writes the unlocked save file (for example `SARC0003`, or
  `memory.dat` for the Autosave). It is the file the editor works with; open it
  again with **Load a save from this computer**, or put it back into a PS5
  download with the recovery option.
- **Save a PS5 container** writes the encrypted file as the PS5 keeps it, for
  Garlic Manager on a jailbroken PS5. It needs the key file.
- **Save an Xbox copy** writes the Xbox-format zip described next.

Save your edits first: the copy is written from the saved version, not from
unsaved draft changes.

### 3.3 Xbox, VIctory and Whiplash

Unlocked Garage reads and writes the Xbox save format, but it has **no Xbox cloud
connection**. Nothing is uploaded to Microsoft or anyone else, and the app cannot
put a save on a retail Xbox by itself.

1. Get the save onto this computer with the tool you normally use to copy Xbox
   saves. The app understands an Xbox cloud-save folder, a **Save Game Data**
   file, a VIctory save, a Whiplash save, and a zip of one.
2. On **CONNECT**, use **Load a save from this computer** and choose the file,
   folder or zip.
3. If the save is encrypted, the key file panel appears; set it up as in
   [2.3](#23-make-sure-the-key-file-is-set-up). The app says clearly when the key
   is missing or wrong.
4. Pick the save, edit it, and click **Save edits** on **Upload / Save**.
5. Under **SAVE A COPY ON THIS COMPUTER**, click **Save an Xbox copy**. The
   download is a zip named like `SARC0003-xbox.zip` with:
   - `SARC0003/Save Game Data` (the container)
   - `SARC0003/Save Game Header`

   For a PC build that reads the Xbox files, use those files directly. For a
   retail Xbox, put them back with the same tool that copied the save off the
   console, following that tool's instructions. Do not expect the zip to install
   on the console by itself.
6. Keep a copy of the original save until the edited one loads. If the game
   refuses it, restore the original with your copy tool.

For **VIctory** and **Whiplash**, the engine and API can also write their import
formats (`/api/platform/export` with `target: "victory"` or `"whiplash"`), but the
React page's copy buttons currently cover Xbox and PS5 files. Use the old page or
the API if you need those formats, and keep a backup either way.

## 4. Restoring an original

- **One save:** on **Upload / Save**, find it under **SAVED EDITS IN THIS
  DOWNLOAD** and click **Put the original back**.
- **The whole download:** close the app and copy the `orig` folder back, or open
  an earlier download from **CONNECT > EARLIER DOWNLOADS**. Earlier downloads and
  backups are still on this computer.
- **A backup file:** on **CONNECT**, use **Load a save from this computer** and
  choose the backup.

## 5. Troubleshooting

| Problem | What to do |
|---|---|
| **Find consoles** finds nothing | Check that Garlic SaveMgr is running and shows an address. Put the PS5 and the computer on the same home network: no guest Wi-Fi, no VPN, no client isolation. Type the address and click **Connect**. |
| The typed address is refused | Include `http://` and the port, for example `http://192.168.1.50:8082`. Allow the app through the firewall on private networks. |
| "The key file is not set up yet" | Open **CONNECT > KEY FILE**, click **Download the key file** or **Load the file myself**, then retry. |
| The key file is rejected | Use the file the app names; it checks the values against a fingerprint. A different game version may need a newer key. |
| The download stops or the PS5 does not answer | Check Garlic SaveMgr, keep the console on the home screen, and click **Download** again. |
| The send-back finishes but the edits are not in the game | You probably edited the Autosave and then loaded another save. Start with **Continue**, or edit a manual save instead. Turn off PS Plus auto-sync for GTA VI, which can restore an older cloud copy. |
| The page cannot reach the console | Start Garlic SaveMgr again and reconnect from **CONNECT**. |
| A job seems stuck | Choose **Cancel** on the job panel, check the console address, and retry. A save already written back stays written. |
| The edited save will not load | Restore the original (**Put the original back**) and send it again. Keep backups before trying experimental edits. |

## 6. Privacy and safety

- The editor and the save decryption run on **your computer**.
- The only network traffic is to **Garlic SaveMgr on your PS5**, the optional key
  file download from GitHub when you click it, and the 3D assets from
  `savegarage.dev` when you open a 3D view.
- There is no account, sign-in, pairing, telemetry, advertising or Xbox cloud
  connection.
- Save files, backups, key values and console addresses stay in the app's data
  folder. Do not post them in public bug reports without removing personal data.
- Unlocked Garage is a fan-made tool under the GPL-3.0, provided **as is** and
  used **at your own risk**. See [TERMS.md](../TERMS.md), [LICENSE](../LICENSE)
  and [NOTICE](../NOTICE).
