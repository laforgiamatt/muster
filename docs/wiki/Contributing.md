[Handbook](Home.md) / **Reference and maintenance**

For changes that affect players, include the matching instructions in your pull request. See [Maintaining the wiki](Maintaining-the-wiki.md).

## Proposing new units

A PR adding a new datasheet ID to `src/engine/references/model-library-11.json` automatically opens a linked issue for rules, costs, images and tests. For proposals without a collection change, put one line per unit in the PR description, outside comments. For example, `New unit: Intercessor Squad`. Use the datasheet name. Quantity changes alone are ignored. The bot appends new items to the same issue and preserves completed checks. Mark withdrawn requests in the issue.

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

---

Related guide · [Maintaining the wiki](Maintaining-the-wiki.md) · [All topics](Home.md)

## Mobile playgroup tests

Run these commands from the repository root in a Python virtual environment.

```sh
python -m pip install playwright==1.62.0
python -m playwright install --with-deps chromium webkit
python mobile/build.py
python tests/test_mobile_groups.py
```

The [GitHub workflow](https://github.com/laforgiamatt/muster/actions/workflows/mobile-groups.yml) runs both browser engines independently. The tests use Pixel 5 and iPhone SE touch layouts, a simulated signed-in profile and two groups with distinct model counts. They check the save destination, standings, player selection, roster preservation, session restoration, sign-out, guest choices and cross-tab draft protection. A simulated roster engine failure also checks the response to late messages.

The security checks verify that an unrelated frame cannot change the active player, even when served from the profile site. They also test the account frame after its origin changes. Signing out must clear linked group access in a second tab. Fixture tokens must stay out of request URLs, visible text, local storage and session storage.

Building the mobile client and installing browsers requires network access. The test intercepts app requests and uses fictional data. It does not exercise physical devices, native passkey prompts or the production database.


## Activate a model

1. Find your [faction issue](https://github.com/laforgiamatt/muster/issues/38). Confirm the current 11th Edition rules and stable datasheet ID. Check for shared kits and aliases first.
2. Add or verify the record in `src/engine/references/catalog.json`. Add its integer ID once to the faction’s `datasheets` array in `model-library-11.json`. Keep incomplete work under `pending`. Never recycle an ID or turn a test fixture into a player's inventory.
3. Check faction-specific rules, equipment presets and art mappings. For a new army supply its own defaults, lore, rule sources and tests. Set `officialName` for a different publisher name and `alliedSources` for external source IDs.
4. Run `python scripts/wiki.py --refresh`, `python mobile/build.py` and `python tests/test_library.py` with the packages in `src/engine/requirements.txt`. Link the faction issue in your PR. [Model library checks](https://github.com/laforgiamatt/muster/actions/workflows/library.yml) exercise every active entry in both planners and PDF formats, plus Tabletop Simulator and desktop packaging.
5. After merge, the Pages build publishes [public model metadata](https://laforgiamatt.github.io/muster/models.json). The [account service copy](https://muster-battle-log.aquatickite129.chatgpt.site/models.json) refreshes on use, normally within five minutes. Missing counts start at zero. If a client is stale, update it and reopen the collection before saving. Existing offline desktop installations need a new download for new rules and units.

See [official comparisons](Checking-points.md) and [friends lists](https://github.com/laforgiamatt/muster/issues/37).

## Testing the sample campaign

Run these commands from the repository root in a Python 3.12 virtual environment on Linux. The tests start their own local server on a free port.

```sh
python mobile/build.py
python -m pip install playwright==1.62.0 pypdf==6.21.4
python -m playwright install --with-deps chromium webkit
python tests/test_campaign.py
```

The test checks the map, guide and table kit under the same path used by GitHub Pages. It also exercises the register on phone and desktop layouts. Pages waits for both browser jobs. When upgrading a GitHub Action, verify its runtime and pin the release commit. The handbook check uploads and downloads a copy on pull requests and compares the files before publication.
