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

## Start a local installation

Use the [setup guide](https://github.com/laforgiamatt/muster/blob/main/services/users/START-HERE.md). You need Docker Desktop for this edition. Keep the database connection string in your personal atlas.env file. Never send or commit it. Keep a backup of both the account volume and your database. Atlas stores the display name, revision, timestamps and a pseudonymous account ID. Passkey registrations, group models, honours and battles stay in the local account volume.

## Build the bundle from source

With Python 3, Node 24, npm and a POSIX shell available, run these commands from the repository root.

```sh
python3 mobile/build.py
sh services/users/package-local.sh
```

Extract services/users/Muster-Local.zip into a new folder and follow START-HERE.md. Do not distribute the folder after adding credentials.
