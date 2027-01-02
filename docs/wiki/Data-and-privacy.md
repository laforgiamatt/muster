[Handbook](Home.md) / **Accounts and leagues**

## What follows you to another device?

| Item | Storage | How to move it |
| --- | --- | --- |
| Model counts | Browser and optional account snapshot | Export a CSV for each army in **My collection**. |
| Saved army | Browser | Use **Rosters → Share file** and **Open file**. |
| PDF worksheets | Downloaded file | Save a copy in a form-capable reader and transfer that file. |
| Scorecard, checklists, local games | Browser | Keep the original browser. Save important details separately before clearing it. |
| Shared results and group names | Playgroup service | Sign in and select a linked group or enter the invite code. |
| Profile name and linked players | Profile service | Sign in with the original passkey. |

Browser data can differ between the hosted app, desktop app, another port or a private window. Check the address before assuming a list has disappeared.

## Playing together

Anyone with the private group code can view the recent activity feed, scorecard, model history and voluntary online names. Use nicknames. A queued result stays in browser storage until delivery or cancellation. Never clear browser data while waiting for a submission. See [Live play](Live-play.md).

## Recovery and deletion

The hosted service attempts one private backup on the first successful request each UTC day. It keeps up to seven days of snapshots and cleans up on the next active day. A day without traffic has no snapshot. The owner dashboard shows the latest recovery date.

Snapshots cover scorecards, recent activity, collection revisions, shared games, playgroups, model counts, profiles, group links, honours and public passkey records. They exclude presence, sessions, temporary login challenges, analytics and device-only files. Deleting your profile removes its live records. Earlier copies may remain until cleanup. The recovery tool skips deleted profiles. Games shared with other players remain in the group.

An operator can restore a recovery point into an empty staging database after an outage. Changes since the snapshot may need to be entered again. A backup cannot reset a lost passkey or recover a roster that only existed on your phone. Export important rosters and model counts yourself.

## Who can see what?

[Group models](Group-models.md) are shared per faction. Anyone with the invite code can read and change these counts. Copying personal counts into the editor only publishes them after you confirm Save to group.

Anyone holding a group code can read its shared battles and submit results. Use nicknames. Keep invite codes, passkey prompts and private notes out of bug reports. A profile links to a name as a convenience. A nickname is not verified ownership.

**Leave group** disconnects the browser. **Unlink** changes your profile. **Delete profile** removes its registration and links. None of these erases a shared result. Use the original recording browser to delete a game. Removing a passkey from your password manager alone does not delete the profile.

---

Related guide · [Global profiles and passkeys](Global-profiles.md) · [All topics](Home.md)

## Account extras

**My collection → Save to account** stores a snapshot per army. **Restore from account** lets you review counts before saving locally. On your profile, import a roster JSON from **Rosters → Share file** to record private Battle Honours by unit. Deleting your profile also removes these backups and awards. [Collection transfers](https://github.com/laforgiamatt/muster/wiki/Account-collections) · [Battle Honours](https://github.com/laforgiamatt/muster/wiki/Battle-Honours) · [Optional reporting](https://github.com/laforgiamatt/muster/wiki/Usage-reporting)

## In-app profile sessions

Muster allows its account screen to open inside the GitHub Pages site and the desktop app at `http://127.0.0.1:8765`. The browser enforces this at the origin level, so other pages under `laforgiamatt.github.io` share that permission. Only use the official app and trusted local software.

The profile service handles passkeys and uses Secure, HttpOnly, partitioned cookies for embedded sign-in. A standalone browser tab has its own sign-in session. Signing out of one may leave the other active. The builder receives your display name to show a profile link and remembers whether to check for a session on reload. It does not store your passkey. If a mobile browser blocks the prompt, use **Open in browser**.

When you sign in, the app receives temporary access to your linked playgroups. These permissions stay in memory. The service checks your session and membership on each request. The browser stores a preference for the last selected group. It cannot grant access on its own. A code entered directly on this device remains available until you leave that group.
