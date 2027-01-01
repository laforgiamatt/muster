# Muster • Field manual builder

40K Army Builder · [Player guide](docs/wiki/Home.md) · [Wiki](https://github.com/laforgiamatt/muster/wiki) · [Shared game history](#shared-game-history) · [How to open a pull request](#how-to-open-a-pull-request) · [Git commands](#open-a-pr-from-the-command-line)

## [Launch Muster on your phone](https://laforgiamatt.github.io/muster/)

Open the link in Safari or Chrome. No installation is needed. Allow a moment for the first load, then choose your army and points limit. For a shortcut, use **Share → Add to Home Screen** on iPhone or **Menu → Add to Home screen** on Android.

The mobile edition runs locally in your browser. Saved rosters stay in that browser. It uses bundled rules and points, so check the official sources before playing.

## Build Your Own List

Choose **Build Your Own List**, an army and a points limit. Select each unit and squad size, then choose **Add unit**. The points display tracks what you picked. Add an eligible Character to unlock the full roster. Configure gear and attachments, choose your detachments, then save or export as usual. **Auto build** can still fill a budget for you.

**Current Warlord** shows the selected model. Change it when multiple choices are legal. Under Core Rules section 25 ([11th Edition reference](https://wahapedia.ru/wh40k11ed/the-rules/core-rules/)), an eligible compulsory Warlord takes priority. If several must lead, choose one of those models. A prohibition takes precedence. The bundled collection includes compulsory rules for Trajann Valoris, Abaddon and Magnus. A CP benefit alone does not require selection. An allied Dreadblade cannot lead Black Legion.

## Shared game history

Use **Game history** in the toolbar of [Muster on the web](https://laforgiamatt.github.io/muster/) or the 3.3.0 desktop app. One player records each game for the group. No GitHub account is needed.

### Start or join a group

1. One player selects **Game history → Create group**. Expand **Group connected · Show code** and select **Copy code**. Keep a backup and send it privately to the other players.
2. Everyone else selects **Game history → Join with code** and pastes the same 32-character code. Repeat on each phone, browser or computer. Pasting a different valid code opens a separate history.
3. Select **Refresh** to fetch recent results. The **Group** and **Device** labels show which entries everyone can see.

### Record a battle

1. Build your army. To reuse lists, save them under **Rosters**. Use **Score** during play to track VP.
2. Choose **Record game** from **Score** or **Game history**. Check the date and both scores. Your current valid roster fills in automatically.
3. Pick a saved opponent roster, or enter their army and units manually. Include counts such as “5 × Rubric Marines”. You can also edit either side to match what actually took the field.
4. Select **Share with group** to store the result online, or **Save on device** to keep it in this browser. Only the shared option uploads a match. Check the history before retrying a failed connection to avoid duplicates.
5. Expand a result to see each side’s VP and pieces. To start fresh, use **Score → New game**. Resetting the scorecard leaves recorded games intact.

### Privacy and corrections

The shared database stores a snapshot of the date, both army labels, unit text and final VP, plus record identifiers and access controls. Roster selections include points, models and the Warlord where available. Later edits to a roster do not change old games. Avoid personal details in the fields. Group sharing needs internet access. Device games and saved rosters stay in browser storage.

Treat the group code like a password. Anyone who has it can read and add games. To correct a game, expand it in the original browser, choose **Delete for group** or **Delete game**, and record the corrected result. Clearing browser data loses local games, membership and the ability to delete your shared entries. **Leave group** disconnects this browser without erasing shared history. Keep the code to rejoin.

## Proposing new units

A PR adding a new datasheet ID to the collection in `app.py` automatically opens a linked issue for rules, costs, images and tests. For proposals without a collection change, put one line per unit in the PR description, outside comments. For example, `New unit: Intercessor Squad`. Use the datasheet name. Quantity changes alone are ignored. The bot appends new items to the same issue and preserves completed checks. Mark withdrawn requests in the issue.

## Download just your datasheets

Choose your army, points and equipment, then select **Download datasheets** below **Download field manual**. The PDF contains only the units in your current roster, with profiles, weapons, abilities and selected upgrades. Use the PDF bookmarks or footer links to jump between units. Choose the full manual for army rules, missions and worksheets.

## Download Muster 3.3.0

Choose the ZIP for your computer from the [latest release](https://github.com/laforgiamatt/muster/releases/latest). Extract the entire ZIP. The desktop builds include Python.

- **Windows x64** — open the Muster folder and double-click Muster.exe.
- **Mac** — choose Apple Silicon or Intel and open Muster.app. The app is not Apple-notarized.

Quit an older version before launching the new one. Choose **How to play** in the toolbar to read the guide, or [download the PDF](https://github.com/laforgiamatt/muster/releases/download/v3.3.0/Muster-How-to-Play.pdf) for fillable worksheets. Start on page 2 and print page 40 at actual size.

This unofficial app opens in your browser and runs locally. Consult the [official downloads](https://www.warhammer-community.com/en-gb/downloads/warhammer-40000/) for rules updates. The optional engine lookup script expects local copies of the core and universal rules PDFs in engine/references/official. The app does not require those files.

## Running from source

Extract the entire ZIP first. Install Python 3.11 or newer from https://www.python.org/downloads/ if needed. Keep all the app files together.

- **Windows** — open the extracted folder, type powershell in its address bar and press Enter. Run `py Start.py` or `python Start.py`.
- **macOS** — open Terminal, type `cd `, drag the extracted folder into Terminal and press Return. Run `python3 Start.py`.
- **Linux** — from the extracted folder run `python3 Start.py`. Install your distribution's Python venv package if necessary.

The launcher opens the app in your browser. If needed it installs ReportLab and Pillow from PyPI into a private .muster-env folder on first launch. Internet access is needed for that installation and for update checks. Keep the terminal open. Stop the app with Ctrl+C. Reopen it from the same folder using the same command.

The launcher listens only on this computer, normally at http://127.0.0.1:8765. If that port is busy the launcher prints the next available address. Collection changes are stored by browser and address. Save a CSV before changing browsers or ports.

## Build a manual

1. Select one of the five armies. Open My collection and edit the individual model counts for that army. Export the CSV as a template for importing changes. Do this for each army you use. Each friend's copy starts with the same original model counts.
2. Choose a budget from 100 to 2,000. Incursion is used up to 1,000 and Strike Force above. Pin required units. The builder maximizes base points within the limit after reserving locked upgrades. Reroll varies equally priced alternatives. Available models, size tiers, rising costs for repeat units and ordinary copy limits apply.
3. Configure a unit to select an equipment package, change a Leader's bodyguard or select a qualifying enhancement. A locked loadout reserves the squad and its size. Applying a change can replace other unlocked units. Clear locks to start over. Automatic enhancements spend spare points on eligible bearers. Turn that option off to leave points unused.
4. Open Rules & points check and paste your current Warhammer 40,000 app export. Review the result before exporting. The comparison checks selected unit names and prices including upgrades. It cannot authenticate the export or prove that gear, attachments and edition match. Recheck it when you change your force.
5. Download the PDF. Use a reader with AcroForm support. The interactive tracker and score fields use manual arithmetic. Save a copy for each battle.

## Scope

Muster contains 47 collection entries across five armies. These are independent builds. Counts include the Apostle's two Disciples and Bile's acolyte. Guard and Sentinel Guard are separate pools. The two Custodes transports share one hull unless you change the setting. Ahriman and Shamans use their indexed profiles. The Prince is unwinged. Black Legion can take one available large Dreadblade. The shared Chaos Rhino pool can be split in My collection. Other models are not reserved between builds.

The library uses the 30 December 2026 11th Edition snapshot powered by Wahapedia. At startup in the browser and before PDF export, the local server checks the Warhammer Community download index, known official PDF contents, official points service availability and secondary price, detachment and stratagem files. Results are cached for one hour. Check again has a one-minute cooldown. The first check may download over 100 MB. The server sends only public file requests to the publishers. No roster or pasted text is sent to them. If all sources are offline the app displays a dated previous result when available. Run python checks.py in the app folder to refresh that local cache separately. A changed source is flagged for review, never silently installed.

PDFs remain drafts. The public points service may refuse access. The Custodes Codex, later publications at new URLs, exact physical equipment, some special options and event-specific requirements require manual confirmation. Supported packages are a subset of possible builds. The app supports the 56 indexed detachments, one Leader per bodyguard and up to three copies of a repeatable Upgrade. Each attached formation can take one enhancement including upgrades. It is an unofficial player aid. Art is illustrative and AI-generated. The illustrated PDF renderer, local data, unit art and font licenses are included. External official source books remain linked. No Codex account or API key is required.

For developers, install engine/requirements.txt and run python verify.py to exercise the builder and check example PDFs.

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
