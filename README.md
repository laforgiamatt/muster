# Muster • Field manual builder

40K Army Builder · [Player guide](docs/wiki/Home.md) · [Wiki](https://github.com/laforgiamatt/muster/wiki) · [Global profiles](docs/wiki/Global-profiles.md) · [Shared game history](#shared-game-history) · [How to open a pull request](#how-to-open-a-pull-request) · [Git commands](#open-a-pr-from-the-command-line)

[**Doing · Active work**](https://github.com/laforgiamatt/muster/issues?q=is%3Aopen%20label%3ADoing) · [All open issues](https://github.com/laforgiamatt/muster/issues) · [Pull requests](https://github.com/laforgiamatt/muster/pulls)

## [Launch Muster on your phone](https://laforgiamatt.github.io/muster/?launch=home)

You can use Muster in your browser or put it on your home screen. **Open the [Muster link](https://laforgiamatt.github.io/muster/?launch=home) on your phone.** If it opens inside a chat app, use the menu to open it in Chrome or Safari.

### Android · Chrome

1. Tap **Install Muster** at the top of the page.
2. Tap **Install** in the Android prompt. If it doesn’t appear, tap **⋮** in Chrome, then **Add to Home screen → Install**.
3. Open the new **Muster** icon and sign in there.

Only see **Create shortcut**? Look for Muster in your app drawer first. If it’s missing, update Chrome and reopen the link online in a regular tab.

### iPhone or iPad · Safari

1. In Safari, tap **Share** (the square with an up arrow).
2. Scroll down and tap **Add to Home Screen**. If it’s missing, check **Edit Actions**.
3. Turn on **Open as Web App** if shown, then tap **Add**.
4. Open **Muster** from the new icon and sign in there.

The install button disappears when Muster can confirm installation. Some browsers can only tell when you launch from the icon. [Help with installation and updates](https://github.com/laforgiamatt/muster/wiki/Mobile-shortcuts)

## Automatic updates and saved data

On a phone or in a web browser, open Muster online. An idle launch checks for a fresh build and reloads after verification. If you have started working, save your draft in **Rosters** and choose **Update now** when ready. Keep the same browser, address and home-screen icon. Reinstalling or clearing site data can erase local records.

On Windows and Mac, download 3.8.4 or later once. Quit the older launcher first. From then on, each launch checks the latest published 3.x release on GitHub. Both platforms use the same portable app files inside the Windows ZIP. Muster verifies GitHub’s SHA-256 checksum, skips native executables and stages the files in your user cache. This trusts the Muster GitHub release publisher. A failed download leaves the previous version available. Changes to the launcher or bundled Python still require a new desktop download.

Updates leave your browser storage and account records in place. Stay in the same browser profile at 127.0.0.1 on port 8765 for desktop. Keep a backup of important local lists and collections using **Rosters → Share file** and **My collection → Export CSV**. Unsaved edits are not backups.

## Build your first roster

Use **Setup**, **Roster**, **Rules** or **Downloads** to jump to that part of the builder. Select your army in Setup. Below the roster, open **Army rules and datasheets** for that army or choose **Detachments** to change the list. Choose your PDF layout under Downloads. My collection manages model counts and links to individual sheets.

### Guided turns

Open **How to play → Guide me through a turn**. Player A takes the first turn. Each step gives the active player a task and the other player a response. Tap the page link for details and **Resume guided turn** to return. Use **Done**, **Skip** or **Undo**. **Pause** saves your place on this device. Reopen the guide after going offline once the app has cached it. The five-round checklist keeps scores separate. Use your mission’s actual end conditions and enter scores yourself.

### Battle reference

Build a list and select **Battle reference · Track models** above the points total. Search by unit or equipment, open **Datasheet** for profiles, or expand **Stratagems** and search for a phase. Check timing, cost and targets before spending CP. Use **Lost** and **Restore** for whole models. The counts stay on this device for the same unit lineup, separate from your collection, opponents and live scores. Choose **Reset casualties** before replaying that lineup.

When starting an army, **Add my models** opens its collection filter. A new squad starts at its minimum size. Older backups leave unlisted model counts alone. Save a manual draft in **Rosters** before switching armies.

Search units by keyword, open **Stratagems** on a unit and choose phone, printer or illustrated PDFs. **Rosters** offers PNG sharing and private device notes. The [handbook](https://github.com/laforgiamatt/muster/wiki) covers the new glossary and compact datasheets. Use the footer to request features or control **Usage reporting**. Feature counts, faction matchups and exact VP differences start on. Existing opt-outs and Global Privacy Control are respected. [What gets reported](https://github.com/laforgiamatt/muster/wiki/Usage-reporting)

### First visit

Choose **Sign in** to use your passkey, **Sign up** to create a profile, or **Continue as guest** to dismiss the prompt on this browser. The header still lets guests sign in later. Opening a private invitation takes you straight to the invitation.

Launch from the installed icon before signing in. On repeat launches the public interface can open from the device cache while Muster checks for updates and verifies your profile online. Each successful profile check renews your login for another year on that browser or installed app. Your name appears in the header after verification. If you clear site data, switch browsers or use private browsing, you may need your passkey again. Sign out when using a shared device.

If your phone blocks the embedded sign-in, choose **Open in browser**. On your next visit, tap **Reconnect in browser** to check that browser’s saved session. Return to Muster after the profile opens. Use the same browser each time. Sign out in the profile you used, since the separate browser and embedded profile can have independent sessions.


Need a group code? Contact [the developer](https://github.com/laforgiamatt) privately or ask your group organizer. Keep invite codes out of public issues and screenshots.

The mobile edition runs locally in your browser. Saved rosters stay in that browser. It uses bundled rules and points, so check the official sources before playing.

After an online visit, the [mobile app](docs/wiki/Mobile-shortcuts.md) can reopen cached presets and guide text offline. Connect for new builds, PDFs and shared updates. The service makes [private recovery copies](docs/wiki/Data-and-privacy.md) on active days. Export device-only rosters separately.

## Switch playgroups without retyping codes

Sign in with your Muster passkey. **Game history** and **Group models** share one **Active playgroup** menu. It lists the groups linked to your profile, with your player name beside each one. Choose a group in either screen to change the results, standings, live tables and shared models you see. Muster remembers your last selection in this browser. On a new device, sign in and select a linked group.

**First visit to a group?** Join with its private invite once, then choose **Link this group**. Muster fills in the code. Check the group name, select your player and choose **Link group**. If your name is missing, use **Game history → Add player** first. Repeat for other groups. A guest group marked **On this device** stays local until linked.

In **Army setup**, choose an army and tap **My account** or **Group · [name]**. If no group is active, use **Choose group**. Review the counts and tap **Start new list**. Switching the active group leaves your existing roster intact. **Build from → Linked groups** lets you borrow a collection for one list while keeping your current game group.

Use **My groups → Unlink** to remove a profile link. Signing out ends profile access. If you also joined by code, use **Leave group** on shared devices. A linked session cannot display the original invitation. Share it from the device that joined by code.

## Personal and group collections

**Drukhari review in 3.7.1** · [Official v1.7 checks](https://github.com/laforgiamatt/muster/wiki/Checking-points) cover listed prices, enhancements and detachment choices. The builders enforce Travelling Players limits and include additional Legends attachments. Manuals calculate starting Pain tokens. Confirm intermediate Voidscarred sizes and specialist equipment before play.

**Drukhari** is available in **My collection**. Choose Drukhari from the army filter, then tap a unit name for its rules or **+ Add** to track models. Open **Drukhari · Army rules and datasheets** to browse the nine detachments. Personal, account and group counts are supported. In Army setup, select Drukhari and your points limit. Generate a list or choose **Build Your Own List**. Export a field manual or datasheets in a text layout while artwork is pending. Legends require explicit selection. Confirm current points, weapon choices and event permissions. [Drukhari reference](https://github.com/laforgiamatt/muster/wiki/Drukhari)

New collections start empty. Under **My collection**, search the database by name or keyword, or choose an army to browse. Select **+ Add**, enter how many models you own, then **Save collection**. Your saved counts stay on this device. **Account and CSV transfers** handles one army at a time. A playgroup’s shared models remain separate.

Muster refreshes device counts across tabs. If you have unsaved changes, the editor keeps your draft and blocks overwriting a newer save. Reopen the collection to review the latest counts. Empty account transfers are blocked. To delete an account copy, use **Profile → My collections → Remove**.

In **Army setup**, select an army and tap **Build from → Change**. Save unfinished work in **Rosters** first.

| Choose | Where the counts come from |
| --- | --- |
| **This device** | Quantities in **My collection** on this browser |
| **Personal account** | Your last ### Battle Honours

After a campaign game, export **Rosters → Share file**, then open **Profile → Rosters & Battle Honours** and import the JSON. Select the right copy of the unit, enter its earned award and an optional battle note, then press **Add honour**. Your campaign determines the effect. The private record stays separate from future roster edits, matched play points and ladder scores. [Example and instructions](https://github.com/laforgiamatt/muster/wiki/Battle-Honours)

**My collection → Account and CSV transfers → Save to account** for this army |
| **Linked groups** | A shared collection from any group linked under **My groups** on your profile |
| **Active group** | The playgroup selected in Game history or Group models. |

For an account or linked group, sign in if prompted, pick the collection and choose **Use this collection → Return to builder**. Check the quantities and choose **Start new list**. Both **Auto build** and **Build Your Own List** use this copy. Choosing a linked group leaves your Game history group and personal counts unchanged.

Select the source again to pick up later edits. Changing armies or reloading returns to **This device**. For Black Legion, eligible allied Knights come from the same source’s Chaos Knights collection.

[Set up shared models with friends](https://github.com/laforgiamatt/muster/wiki/Group-models)

Choose **Sign in** on the main page to open your passkey profile. **Group models** uses your Game history code. Select an army, enter counts or copy your own, then confirm **Save to group**. Anyone with the code can edit them. **Use group models** starts a fresh list without replacing private counts. [Group guide](docs/wiki/Group-models.md)

[Create a profile](https://muster-battle-log.aquatickite129.chatgpt.site/signup) with a passkey or join a group with its private code. Profiles, shared results and group collections run on the hosted service even when your computer is off. [Moving from the retired server edition](docs/wiki/Muster-Local.md)

## Check official points

[Daily official checks](https://github.com/laforgiamatt/muster/actions/workflows/official.yml) run at 09:17 UTC, on relevant updates to main and on demand. [Read the results](https://github.com/laforgiamatt/muster/wiki/Checking-points). Differences or incomplete checks open a single review issue. Corrected prices and rules go through review before publication.


Open [Faction Points](https://40k-rules.warhammer-community.com/en) and check model counts, repeat costs and upgrades. In Muster, open **Rules & points check**, paste a fresh Warhammer 40,000 app export and select **Compare roster**. The export stays on your device.

**1 January 2027 · Muster 3.4.1** — A [GitHub runner](https://github.com/laforgiamatt/muster/actions/runs/53219320540) loaded all five official v1.7 faction tables after another network returned HTTP 403. All 47 collection entries matched the published base prices, including size and repeat tiers. The [Custodes follow-up](https://github.com/laforgiamatt/muster/actions/runs/53219674654) found the 230-point **Venerable Land Raider** under **Legends**. Check your event rules before fielding it. This was a one-time check. Mobile and desktop continue to use bundled prices. [Faction links, checks and limitations](docs/wiki/Checking-points.md)

## Build Your Own List

Choose **Build Your Own List**, an army and a points limit. Choose a unit, squad size and **Weapons & equipment** package. Check the equipped price and select **Add unit**. The points display tracks what you picked. Add an eligible Character to unlock the full roster. Configure gear and attachments, choose your detachments, then save or export as usual. **Auto build** can still fill a budget for you.

On phones, **More tools** opens rules, comparison, calculators and Tabletop Simulator export. Drukhari exports use a text layout. Each new illustrated field manual randomly selects one of five covers for its faction. Each new PDF draws one of five illustrations for each supported unit and includes a short in-character remark labelled Field fiction. Saved PDFs keep the same art and text.

**Current Warlord** shows the selected model. Change it when multiple choices are legal. Under Core Rules section 25 ([11th Edition reference](https://wahapedia.ru/wh40k11ed/the-rules/core-rules/)), an eligible compulsory Warlord takes priority. If several must lead, choose one of those models. A prohibition takes precedence. The model database includes compulsory rules for Trajann Valoris, Abaddon and Magnus. A CP benefit alone does not require selection. An allied Dreadblade cannot lead Black Legion.

## The Thirteenth Toll

Choose **More tools → Sample campaign**. No account, collection or roster is required. Open the [campaign guide](https://laforgiamatt.github.io/muster/campaign/guide.pdf) online and print the [table kit](https://laforgiamatt.github.io/muster/campaign/table-kit.pdf) before playing. Read page 10 aloud, then open **Deployment map & scoring** and tap the map to zoom.

Play all three missions in order. Enter each side’s final VP including any bell bonus, then enter Echoes separately. A 65–65 draw gives one mark each even if Chaos has more Echoes. The register only uses Echo leads to break a tie in total marks after three complete games.

Scores and notes stay in this browser profile on this device. They are visible to other people using it and do not affect group standings. Leave unfinished battles blank. **Clear campaign register** asks for confirmation and clears only these three entries.
## Live play in 3.9.1

Four players can run two games in the same group. Open **Game history → Live scorecards**. One player from each pair picks a different free table, taps **Choose players**, selects both names and taps **Start scorecard**. Teammates tap the matching table to follow the score or enter points.

Each table tracks five rounds independently. Save scores as you play. Have one player per table choose **Record result** and share the finished game. Confirm it in Game history before clearing that table. The other game continues uninterrupted. Existing games stay on Table 1. Update all devices to 3.6.1 or later to see additional tables.

Shared games can queue offline and retry on reconnect. Open **My online status** to show your name, or stay hidden. **Group activity** shows recent changes. In **Group models → Revision history**, preview any of the last ten saves and load it for review.

[Live play and offline guide](docs/wiki/Live-play.md) · [Create a profile](https://muster-battle-log.aquatickite129.chatgpt.site/signup)

## Shared game history

Open **Game history** in [Muster](https://laforgiamatt.github.io/muster/) or the 3.6 desktop app. Guests can play without signing in.

### Join or start a playgroup

**Play from a phone, even when the host’s laptop is off**

1. Open [Muster](https://laforgiamatt.github.io/muster/?launch=home) in Chrome or Safari. Under **Game history**, create a group or join your existing hosted group.
2. Choose **Invite → Copy phone link** or **Share invite** where available. Send it privately. Anyone with the link can access shared games, add players and edit group model counts.
3. Your friend opens the link and taps **Join group**. Open **Group models** for the selected army or stay in **Game history** to see standings. Only one player needs to submit each result with **Share with group**.

Keep Game history open to see new results and ladder changes automatically. Group models also updates while visible. The hosted service checks a small revision number about once a second during an open request. Updates pause when you switch apps and resume when you return. Players need an internet connection. No installation, personal account or database credentials are required. Games saved with **Save on device** stay in the browser that recorded them.


- **Join with code** accepts seven letters or digits. Older 32-character codes still work. If you only see a prompt for a long code, reload the site or update the desktop app.
- **Create group** lets you name a group, list players separated by commas and optionally choose an unused seven-character code. Leave the code blank to generate one.
- **Invite → Copy code** copies your group code. Share it privately. Anyone with it can see the games, add members and report results. Use nicknames. A code is intended for friendly groups and is not proof of identity.
- Choose **Add player** to add a new nickname. Pick **Invite → Leave group** to switch groups. Save the code first so you can get back in.

### Record a game

1. Use **Score** during play. Select **Record game** from the scorecard or Game history. Have one player record the match.
2. Check the date, select two different players and confirm the final victory points. Your current army fills in automatically. Pick a saved opposing roster or enter the army and pieces by hand.
3. **Share with group** stores both nicknames, armies, unit lists, date and VP online. **Save on device** keeps the result in this browser only. Resetting the scorecard leaves saved games intact.
4. Standings update automatically while open. Choose **Refresh** to check again. Expand a game to see the army lists. To correct a result, use the original browser to delete that game and record it again. Clearing browser data removes your device history and the ability to delete your shared entries.

The ladder awards 3 points for a win, 1 for a draw and 0 for a loss. Ties use total VP scored minus total VP conceded. Equal records on both metrics share a rank. Games without two named players and device-only results do not count.

### Accounts, passkeys and local play

Every account has a private [global profile](https://muster-battle-log.aquatickite129.chatgpt.site/profile). It combines all recorded results for your linked players, with separate records for each group. Find your stable player ID under **Profile settings**.

Open your profile and expand **Profile picture**. Search by unit or faction, tap an illustration to preview it, then choose **Save picture**. Choose **Use initial** and save to remove it. Your picture follows your account across devices and appears beside your linked name in **Game history** for each playgroup. Anyone with group access can see it. If several accounts link the same name, the ladder shows an initial. The app header uses your browser tab icon independently.

| Where you play | What gets saved | What you need |
| --- | --- | --- |
| On this device | Games saved in this browser, your collection and saved rosters | No account. Clearing browser data can erase these records. |
| With a playgroup | Shared results, player names and standings for your group | A private invite code. Even a group playing around one table uses the online service for shared games. |
| With a Muster account | A personal view of recent shared battles from linked groups | A passkey and the nickname you use in each group |

A **passkey** is a sign-in credential saved by your device or password manager. Approve the prompt with your normal device unlock, such as a PIN, fingerprint or face scan. Muster receives proof of the sign-in. Your PIN and biometric data stay with your device. No ChatGPT login, AI tokens or subscription are required.

#### Set up an account

1. Select **Sign in** at the top of Muster. If you already see your name, tap it to open your profile.
2. Under **New player?**, enter a display name and choose **Create profile**.
3. Approve the passkey prompt. Choose a synced passkey provider if you want to use several devices. There is no email reset if you lose access to the passkey.
4. Returning players choose **Sign in with a passkey**. If your phone blocks embedded sign-in, choose **Open in browser** and use your usual passkey in Safari or Chrome. The browser and the app may keep separate sessions.

On GitHub Pages and the default desktop address (port 8765), sign-in opens inside Muster. After sign-in, **Done** returns to the builder. Other desktop ports open a separate profile tab. The header shows your display name when Muster verifies your session. Select it to edit your profile, link groups or sign out. On a shared device, sign out in each browser you used and leave your group separately.

#### Link an existing player

1. If you joined by code, select **Link this group** in Game history to fill it in automatically, then jump to step 3. Otherwise ask a member for the invite code.
2. Choose **Sign in or create profile**. Under **My groups**, paste the invite code and choose **Find group**. Check the group name, then select your existing player from **My name in this group**. Your profile name can be different.
3. Choose **Link group**. Previous shared games under that nickname appear in **Recent battles**. Keep selecting that same player when recording new games. There is no need to add a second player or re-enter matches.

Repeat for other groups. Each account links one nickname per group. Linking another name for the same group changes the filter. Lifetime totals include all matching shared games. **Recent battles** shows up to 100 games across linked groups. Linking does not verify identity, reserve a nickname, merge accounts or upload device-only games. **Unlink** removes the connection. **Delete profile** removes the profile, passkey registration and links. Both leave shared games and standings intact.

## Proposing new units

[All faction issues](https://github.com/laforgiamatt/muster/issues/38) · [Friends lists](https://github.com/laforgiamatt/muster/issues/37) · [Model library checks](https://github.com/laforgiamatt/muster/actions/workflows/library.yml)

Each active ID in the [model library](src/engine/references/model-library-11.json) feeds both builders, official checks, the account and playgroup model list, wiki tables, desktop packaging and PDF export tests. The larger rules catalogue contains unreviewed entries too. [Follow the contribution guide](docs/wiki/Contributing.md) to activate a model.


A PR adding a new datasheet ID to `src/engine/references/model-library-11.json` automatically opens a linked issue for rules, costs, images and tests. For proposals without a collection change, put one line per unit in the PR description, outside comments. For example, `New unit: Intercessor Squad`. Use the datasheet name. Quantity changes alone are ignored. The bot appends new items to the same issue and preserves completed checks. Mark withdrawn requests in the issue.

## Download just your datasheets

Choose your army, points and equipment, then select **Download datasheets** below **Download field manual**. The PDF contains only the units in your current roster, with profiles, weapons, abilities and selected upgrades. Use the PDF bookmarks or footer links to jump between units. Choose the full manual for army rules, missions and worksheets.

## Download Muster 3.9.1

Choose your computer below and extract the entire ZIP. Python is included. [All 3.9.1 downloads](https://github.com/laforgiamatt/muster/releases/tag/v3.9.1)

- [Windows x64](https://github.com/laforgiamatt/muster/releases/download/v3.9.1/Muster-3.9.1-Windows-x64.zip) — open the Muster folder and double-click Muster.exe.
- [Mac Apple Silicon](https://github.com/laforgiamatt/muster/releases/download/v3.9.1/Muster-3.9.1-Mac-Apple-Silicon.zip) or [Mac Intel](https://github.com/laforgiamatt/muster/releases/download/v3.9.1/Muster-3.9.1-Mac-Intel.zip) — open Muster.app. The app is not Apple-notarized.

Quit an older version before launching the new one. Choose **How to play** in the toolbar to read the guide, or [download the PDF](https://github.com/laforgiamatt/muster/releases/download/v3.9.1/Muster-How-to-Play.pdf) for fillable worksheets. Start on page 2 and print page 40 at actual size.

This unofficial app opens in your browser and runs locally. Consult the [official downloads](https://www.warhammer-community.com/en-gb/downloads/warhammer-40000/) for rules updates. The optional engine lookup script expects local copies of the core and universal rules PDFs in src/engine/references/official. The app does not require those files.

## Running from source

Extract the entire ZIP first. Install Python 3.11 or newer from https://www.python.org/downloads/ if needed. Keep all the app files together.

- **Windows** — open the extracted folder, type powershell in its address bar and press Enter. Run `py Start.py` or `python Start.py`.
- **macOS** — open Terminal, type `cd `, drag the extracted folder into Terminal and press Return. Run `python3 Start.py`.
- **Linux** — from the extracted folder run `python3 Start.py`. Install your distribution's Python venv package if necessary.

The launcher opens the app in your browser. If needed it installs ReportLab and Pillow from PyPI into a private .muster-env folder on first launch. Internet access is needed for that installation and for update checks. Keep the terminal open. Stop the app with Ctrl+C. Reopen it from the same folder using the same command.

The launcher listens only on this computer, normally at http://127.0.0.1:8765. If that port is busy the launcher prints the next available address. Collection changes are stored by browser and address. Save a CSV before changing browsers or ports.

## Build a manual

1. Choose an army. Open **My collection**, search for your models, select **+ Add**, enter your quantities and choose **Save collection**. You can also build from a saved account or shared playgroup.
2. Choose a budget from 100 to 2,000. Incursion is used up to 1,000 and Strike Force above. Pin required units. The builder maximizes base points within the limit after reserving locked upgrades. Reroll varies equally priced alternatives. Available models, size tiers, rising costs for repeat units and ordinary copy limits apply.
3. Configure a unit to select an equipment package, change a Leader's bodyguard or select a qualifying enhancement. A locked loadout reserves the squad and its size. Applying a change can replace other unlocked units. Clear locks to start over. Automatic enhancements spend spare points on eligible bearers. Turn that option off to leave points unused.
4. Open Rules & points check and paste your current Warhammer 40,000 app export. Review the result before exporting. The comparison checks selected unit names and prices including upgrades. It cannot authenticate the export or prove that gear, attachments and edition match. Recheck it when you change your force.
5. Download the PDF. Use a reader with AcroForm support. The interactive tracker and score fields use manual arithmetic. Save a copy for each battle.

## Scope

Each field manual opens with an original narrated scene and a character perspective. Datasheets mix field observations with short lines about other units in the list. Generated locally, with no account required.

### Custom points and No limit

Enter any positive whole points budget or select **No limit**. Both builders show the actual cost. No limit builds from available models and retains normal unit eligibility, Warlord and copy checks. Save and reload the setting with your roster. Choose a preset to return to a fixed budget.

Above 2,000 points or without a limit, Muster marks the game **Custom**. It keeps Strike Force copies, allies, 3 detachment points and 4 enhancements as house rules. Fixed custom budgets reserve up to half the budget. For unlimited games agree a reserve allowance with your opponent.

### Three new armies

Aeldari (99), Imperial Knights (22) and Space Marines (116) are available in personal and group collections. Start with **My collection**, search for a unit and enter the number of models you own. Select **Army setup**, choose your collection and build automatically or by hand.

- **Aeldari** · Use Devoted of Ynnead for Ynnari and bring Yvraine or The Yncarne to lead them. For the 2,100-point Phantom Titan, allow room for an eligible Warlord or select **No limit**. The Drukhari allies retain their own roster IDs. Avoid counting the same miniatures twice.
- **Imperial Knights** · Choose a Character and record your oath. Check Bondsman abilities and timing on each sheet.
- **Space Marines** · Keep a single Chapter. This collection covers the main Space Marines list. Separate supplement armies are outside this release.

Pin a dedicated transport or select one manually and include a compatible passenger. Muster assigns whole units. Confirm split squads, individual equipment, Chapter-specific combinations and enhancements with your current rules. The rosters are drafts. New illustrations are generated interpretations and can differ from the miniature.

Muster supports 489 entries across nine armies. The [five-faction update](https://github.com/laforgiamatt/muster/issues/38) covers 36 Adeptus Custodes, 31 Grey Knights, 85 Chaos Space Marines under Black Legion, 34 Thousand Sons and 20 Chaos Knights. The Drukhari library includes 30 native entries and 16 allied sheets.

Choose an army in **My collection** and tap a unit name for its rules. Under the main roster, open **Army rules and datasheets** for detachments, enhancements and Stratagems. New entries start at zero and use text layouts until illustrated. Pin or manually select Legends only by agreement. For automatic builds, pin Support units to reserve a bodyguard. A formation can have one Leader and one Support. Support must attach.

The shared Chaos Rhino appears once in My collection. Counts include the Apostle’s two Disciples and Bile’s acolyte. Guard and Sentinel Guard are separate pools. The Custodes Land Raider and Coronus share one hull unless you change the setting. Black Legion can take an available Desecrator or Abominant as a Dreadblade. The shared Chaos Rhino pool can be split in My collection. Other models are not reserved between builds.

### Imperial Armour and Custodes sources

The [official comparison](https://github.com/laforgiamatt/muster/actions/runs/53333474452) checks public prices and available rules files. For the 9 December 2026 update, see [Chaos Knights v1.3, pp. 7–24](https://assets.warhammer-community.com/eng_09-12_warhammer_40000_faction_pack_chaos_knights-bhrr78q4tc-a8ipwgohad.pdf#page=7) and [Grey Knights v1.3, pp. 7–8](https://assets.warhammer-community.com/eng_09-12_warhammer_40000_faction_pack_grey_knights-r8eqv1lhwz-eowsyoemht.pdf#page=7). The Magaera and Styrix use 4 strike or 12 sweep attacks. The later 5/15 updates name other Knights. The Moirax needs a successful hit for Conversion. The Lancer’s printed Shock Charge names Tank Shock. Ask the organiser before applying it to Crushing Impact. The Thunderhawk sheet omits Frame and permits both weapon swaps.

[Wahapedia’s Custodes index](https://wahapedia.ru/wh40k11ed/factions/adeptus-custodes/) cites app 2.9.0, December 2026. Its [Ares](https://wahapedia.ru/wh40k11ed/factions/adeptus-custodes/Ares-Gunship) and [Orion](https://wahapedia.ru/wh40k11ed/factions/adeptus-custodes/Orion-Assault-Dropship) pages explicitly identify 11th Edition. All 36 entries and 13 detachments were checked against the secondary source. Null Maiden Vigil permits an Anathema Psykana Character as Warlord. Trajann still takes priority. The full Custodes Codex and its private app text remain independently unverified.

The library uses the 30 December 2026 11th Edition snapshot powered by Wahapedia. On desktop, at startup and before PDF export, the local server checks the Warhammer Community download index, known official PDF contents, official points service availability and secondary price, detachment and stratagem files. Results are cached for one hour. Check again has a one-minute cooldown. The first check may download over 100 MB. The server sends only public file requests to the publishers. No roster or pasted text is sent to them. If all sources are offline the app displays a dated previous result when available. Run python src/checks.py in the app folder to refresh that local cache separately. A changed source is flagged for review, never silently installed.

PDFs remain drafts. The public points service may refuse access. The Custodes Codex, later publications at new URLs, exact physical equipment, some special options and event-specific requirements require manual confirmation. Supported packages are a subset of possible builds. The app supports the 109 indexed detachments, one Leader and one Support per bodyguard and up to three copies of a repeatable Upgrade. Each attached formation can take one enhancement including upgrades. It is an unofficial player aid. Art is illustrative and AI-generated. The illustrated PDF renderer, local data, unit art and font licenses are included. External official source books remain linked. No Codex account or API key is required.

The [Mobile playgroups checks](https://github.com/laforgiamatt/muster/actions/workflows/mobile-groups.yml) run on pull requests and pushes to main. They check group switching, profile message handling, cross-tab sign-out and group token privacy in Chromium and WebKit with fictional accounts. See [how to run the tests](docs/wiki/Contributing.md#mobile-playgroup-tests).

For developers, install src/engine/requirements.txt and run python tests/verify.py to exercise the builder and check example PDFs.

## Contributing

Pull requests are welcome! A pull request (PR) asks the maintainer to review a change you made in your own copy of Muster. You need a GitHub account, but you can do everything in a browser without installing Git or getting write access.

**Already committed your changes on GitHub?** Skip to step 4 and use the branch where you saved them.

### How to open a pull request

1. **Make your own copy.** Sign in to GitHub and [fork Muster](https://github.com/laforgiamatt/muster/fork). Choose your account as the owner and select **Create fork**. If you already have a fork, open it and use **Sync fork → Update branch** if offered.
2. **Create a branch.** In your fork, open the **main** dropdown, type a short name like `fix-rhino-points`, then select **Create branch**. Check that the dropdown shows your new branch.
3. **Save your change.** Open the file, select the pencil icon, and edit it. Select **Commit changes**, write a short summary, and confirm the commit on your new branch. A commit saves the edit. You still need to submit it for review.
4. **Compare your branch with Muster.** In your fork, select your branch and choose **Contribute → Open pull request**. You can also [open the comparison page](https://github.com/laforgiamatt/muster/compare) and select **compare across forks**. Check these four settings.

   | GitHub field | Select |
   | --- | --- |
   | Base repository | `laforgiamatt/muster` |
   | Base | `main` |
   | Head repository | Your fork, usually `YOUR-USERNAME/muster` |
   | Compare | The branch containing your commit, such as `fix-rhino-points` |

5. **Submit for review.** Check the file differences, then choose **Create pull request**. Give it a title, explain what changed and how you tested it, and include the official source and page or section for rules corrections. Select **Create pull request** again to submit.
6. **Confirm it arrived.** Look for your title and PR number in [Muster’s open pull requests](https://github.com/laforgiamatt/muster/pulls). GitHub requests review from @laforgiamatt when the PR is ready. If you made a draft, select **Ready for review**. Further commits to the same branch update the same PR.

### Open a PR from the command line

This is an alternative to the browser steps above. Install [Git](https://git-scm.com/downloads) and [GitHub CLI](https://cli.github.com/). Use PowerShell on Windows or Terminal on macOS or Linux. Run one line at a time, and stop if a command fails.

**1. Sign in.** Choose your own GitHub account. If you are already signed in, check it with `gh auth status` and skip the login command.

```sh
git --version
gh --version
gh auth login --hostname github.com --git-protocol https --web
gh auth setup-git
gh api user --jq .login
```

Write down the login from the last line. Replace `YOUR-USERNAME` below with that login. If Git has never been set up on this computer, use the two `git config` commands in step 2.

**2. Get your own copy.** Start in a folder that does not already contain a folder named `muster`. If you already have a fork on GitHub, skip the first line. If your fork is already cloned on this computer, just open its folder and run `git remote -v`.

```sh
gh repo fork laforgiamatt/muster --clone=false
git clone https://github.com/YOUR-USERNAME/muster.git
cd muster
git remote -v
```

Check that `origin` points to your fork. If you need to set your Git identity, replace both quoted values below. Use your [GitHub noreply email](https://github.com/settings/emails) to keep your personal address private.

```sh
git config user.name "Your display name"
git config user.email "Your GitHub noreply address"
```

**3. Create a branch and edit a file.** Start with a clean working tree. This example updates the README. Choose a new branch name for each separate PR and use it consistently.

```sh
git status
git fetch https://github.com/laforgiamatt/muster.git main
git switch -c improve-guide FETCH_HEAD
```

Open `README.md` in your editor, make a useful change and save it. For a different change, replace `README.md` with the actual file path and adjust the commit message. Only stage files you intend to share.

```sh
git status
git add -- README.md
git diff --cached
git commit -m "Clarify the first steps in the Muster guide"
git push -u origin improve-guide
```

**4. Submit the PR.** Replace `YOUR-USERNAME` again. Follow the prompts to describe the change and testing, then choose **Submit**. Save the PR URL that GitHub prints.

```sh
gh pr create --repo laforgiamatt/muster --base main --head YOUR-USERNAME:improve-guide
gh pr list --repo laforgiamatt/muster --author "@me"
```

If you already pushed a branch, you can start at step 4 with its name. To check the status and requested reviewers, replace `123` with your PR number.

```sh
gh pr view 123 --repo laforgiamatt/muster --json url,state,isDraft,reviewRequests
```

If `isDraft` is true and you are ready for review, run `gh pr ready 123 --repo laforgiamatt/muster` with your PR number.

**5. Respond to feedback.** Switch back to the same branch with `git switch improve-guide`, edit and save the file, then run these commands. GitHub updates the existing PR automatically.

```sh
git add -- README.md
git diff --cached
git commit -m "Address review feedback"
git push origin improve-guide
```

### Trouble opening a PR?

- **“There isn’t anything to compare”** — Check that your commit appears in your fork on GitHub. If you edited locally, push your branch to your fork first. If you committed to your fork’s `main`, use that as **Compare** and keep the original Muster repository as **Base repository**.
- **Permission denied** — Check the repository owner at the top of the page. Save edits in your own fork. If you edited a downloaded ZIP, copy your changes into the matching files in step 3.
- **No green button** — Use the comparison link in step 4. On a phone, try the browser’s **Request Desktop Site** option. If GitHub links to an existing PR for your branch, open that PR instead.
- **Still stuck or just reporting a bug?** [Open an issue](https://github.com/laforgiamatt/muster/issues/new) with the step where you got stuck and the exact error message. Remove private information from screenshots before posting.


## Project layout

Run `python Start.py` from an extracted checkout with Python 3.11 or newer.

| Folder | Contents |
| --- | --- |
| [src](src/) | App, interface, rules, artwork and printable guide |
| [mobile](mobile/) | GitHub Pages build and browser worker |
| [desktop](desktop/) | Windows and macOS packaging |
| [scripts](scripts/) | Reader and source archive builders |
| [tests](tests/) | Roster, rules, UI and PDF checks |
| [docs](docs/) | Player and contributor guides |

## Keeping the handbook current

Update the [player handbook](docs/wiki/Home.md) alongside changes to player-facing features. Give new tasks their own pages and link them from Home and the sidebar. Run `python scripts/wiki.py --refresh` after army data changes, then `python scripts/wiki.py` to check navigation and tables. The handbook workflow publishes reviewed pages from main. See [Maintaining the wiki](docs/wiki/Maintaining-the-wiki.md).

## Account extras

**My collection → Account and CSV transfers → Save to account** stores a snapshot per army. **Restore from account** lets you review counts before saving locally. On your profile, import a roster JSON from **Rosters → Share file** to record private Battle Honours by unit. Deleting your profile also removes these backups and awards. [Collection transfers](https://github.com/laforgiamatt/muster/wiki/Account-collections) · [Battle Honours](https://github.com/laforgiamatt/muster/wiki/Battle-Honours) · [Optional reporting](https://github.com/laforgiamatt/muster/wiki/Usage-reporting)
