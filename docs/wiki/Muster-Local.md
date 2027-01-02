[Handbook](Home.md) / **Optional hosting**

## Which version should I use?

Keep using the [public builder](https://laforgiamatt.github.io/muster/) for shared groups across devices. Its existing online account service works while your computer is off. Group counts refresh when you reopen Group models. Saving against an older revision prompts you to review the latest counts.

**Muster Local** is a separate edition for one computer. It runs a private server with Socket.IO and your choice of a local database or MongoDB Atlas Free. It uses a separate passkey and separate group codes. No Render account is required.

| Capability | Public builder | Local with Atlas Free |
| --- | --- | --- |
| Friends can join from home | Yes | Localhost only |
| Available when your PC is off | Yes | Stored names remain in Atlas. The app needs your computer running. |
| Display name changes | Reload your profile | Another open profile tab receives a change notice |
| Group collection | Shared online | Shared within this local installation |

## Double-click edition for Atlas

1. From [Muster downloads](https://github.com/laforgiamatt/muster/releases/tag/v3.4.2) choose **Muster-Local** for Windows x64, Mac Apple Silicon or Mac Intel. Keep your private atlas.env file outside the extracted folder if you intend to share the app.
2. Extract the entire ZIP. Double-click **Start Muster.cmd** on Windows or **Start Muster.command** on macOS. Select atlas.env when asked. The launcher remembers the path and opens your browser at http://localhost:8787. The app includes Node.js. No Docker or Python installation is needed.
3. Leave the launcher window open. Press Ctrl+C there to stop. Use **Test Atlas** for a connection check that creates and removes a temporary record. If the file picker is unavailable, put atlas.env beside the launcher. Never share that configured folder.

The launchers are unsigned and Mac builds are unnotarized. Internet access and Atlas network permission for the current computer are required. Quit the Docker edition before starting. Existing Docker or public profiles will not automatically appear.

## Optional Docker installation

Use the [setup guide](https://github.com/laforgiamatt/muster/blob/main/services/users/START-HERE.md). You need Docker Desktop for this edition. Keep the database connection string in your personal atlas.env file. Never send or commit it. Keep a backup of both the account volume and your database. Atlas stores the display name, revision, timestamps and a pseudonymous account ID. Passkey registrations, group models, honours and battles stay in the local account volume.

## Build the bundle from source

With Python 3, Node 24, npm and a POSIX shell available, run these commands from the repository root.

```sh
python3 mobile/build.py
sh services/users/package-local.sh
python3 services/users/desktop-pack.py packages
```

Extract services/users/Muster-Local.zip into a new folder and follow START-HERE.md. Do not distribute the folder after adding credentials.
