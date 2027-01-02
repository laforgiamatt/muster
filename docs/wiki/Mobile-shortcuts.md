[Handbook](Home.md) / **Install and update Muster**

Open [Muster](https://laforgiamatt.github.io/muster/?launch=home) directly in a normal browser tab. Links inside chat apps often open a limited browser.

## Android

In Chrome, tap **Install Muster** or use **⋮ → Add to Home screen → Install**. Confirm the system prompt. Launch the new icon and check that the browser address bar is gone. If you only see **Create shortcut**, check Chrome for updates, look in your app drawer for an existing installation and reopen the link above while connected. Your browser controls installation.

## iPhone and iPad

In Safari choose **Share → Add to Home Screen**. Turn on **Open as Web App** if offered, then tap **Add**. If the action is missing, scroll down to **Edit Actions**.

## Check that sign-in survives a restart

1. Open Muster **from its new icon** while online. Sign in and confirm your name appears at the top. Sign-in in a regular tab may use different storage.
2. Close Muster from the app switcher. Open the same icon again and wait for your name and linked groups to return.
3. If you used **Open in browser**, choose **Reconnect in browser**. The browser checks its own session. Return to Muster after the profile opens.
4. On shared devices, sign out from the same profile. Close and reopen the app to check that your name and linked groups are gone. Groups joined with a code on the device remain available separately.

The icon can now open a cached copy of the public interface immediately. Muster checks for updates in the background and verifies your profile online. A cached home screen alone does not confirm a login. Use **Check for updates** if you see an old version.

## Already have an old shortcut?

Export important lists via **Rosters → Share file** and counts via **My collection → Export CSV** first. Open the link above and launch the new icon before removing an old shortcut. Browser and installed storage can differ. Keep the old copy until your data is safe.

Use **Check for updates** while online. Muster also checks at launch, on return and periodically. A fresh launch automatically opens a verified update while the page is idle. Once you interact, Muster waits for permission. If a release appears, save your list before choosing **Update now**. **Later** keeps your active session. An internet connection is needed for the full web app.

---

[All topics](Home.md) · [Troubleshooting](Troubleshooting.md)

## What works offline

Open Muster once online and let the first load finish. The app can reopen the cached interface, guide text and previously used army presets when the connection drops. New images, custom builds, PDF generation, account access and shared updates can require a connection. Save an important PDF to your device before travelling. Once connected, reopen the group to confirm any result you tried to share.

## Installation checks

A [clean Chromium test on GitHub Actions](https://github.com/laforgiamatt/muster/actions/runs/53216836509) loaded the published site with a Pixel 7 browser profile. The manifest and installation checks reported no errors, the service worker controlled the page and **Install Muster** appeared. Browser simulations also checked saved rosters across updates on Android and iPhone. The final installation prompt depends on your device and browser.

## Automatic updates and saved data

On a phone or in a web browser, open Muster online. An idle launch checks for a fresh build and reloads after verification. If you have started working, save your draft in **Rosters** and choose **Update now** when ready. Keep the same browser, address and home-screen icon. Reinstalling or clearing site data can erase local records.

On Windows and Mac, download 3.8.4 or later once. Quit the older launcher first. From then on, each launch checks the latest published 3.x release on GitHub. Both platforms use the same portable app files inside the Windows ZIP. Muster verifies GitHub’s SHA-256 checksum, skips native executables and stages the files in your user cache. This trusts the Muster GitHub release publisher. A failed download leaves the previous version available. Changes to the launcher or bundled Python still require a new desktop download.

Updates leave your browser storage and account records in place. Stay in the same browser profile at 127.0.0.1 on port 8765 for desktop. Keep a backup of important local lists and collections using **Rosters → Share file** and **My collection → Export CSV**. Unsaved edits are not backups.
