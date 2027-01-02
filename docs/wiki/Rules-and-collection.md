[Handbook](Home.md) / **Reference and maintenance**

## Model database

The bundled 11th Edition index in `src/engine/references/catalog.json` holds datasheets and rules keyed by ID. The library manifest `model-library-11.json` lists supported sheets. A faction marked `referenceOnly` is available for collections and rules without entering the roster planner. Personal and group quantities do not belong in either file.

For a proposed unit, add its numeric datasheet ID to the faction’s **pending** array. Pending IDs stay out of search and generated lists. Before moving an ID to **armies → datasheets**, verify its faction, rules, points, legal sizes, equipment, Leader options and artwork. Update the hosted collection mapping, preserve earlier inventories and test mobile, desktop and PDF output. For a new faction, also add its detachment support and presentation details. An indexed datasheet alone does not make a unit playable.

## What the app checks

See [Check official points](Checking-points.md) for faction links, pricing examples and instructions for comparing an app export.

Muster supports 252 entries across six armies. The [five-faction update](https://github.com/laforgiamatt/muster/issues/38) covers 36 Adeptus Custodes, 31 Grey Knights, 85 Chaos Space Marines under Black Legion, 34 Thousand Sons and 20 Chaos Knights. The Drukhari library includes 30 native entries and 16 allied sheets.

Choose an army in **My collection** and tap a unit name for its rules. Open **Army rules and datasheets** for detachments, enhancements and Stratagems. New entries start at zero and use text layouts until illustrated. Pin or manually select Legends only by agreement. For automatic builds, pin Support units to reserve a bodyguard. A formation can have one Leader and one Support. Support must attach.

The shared Chaos Rhino appears once in My collection. Counts include the Apostle’s two Disciples and Bile’s acolyte. Guard and Sentinel Guard are separate pools. The Custodes Land Raider and Coronus share one hull unless you change the setting. Black Legion can take an available Desecrator or Abominant as a Dreadblade. The shared Chaos Rhino pool can be split in My collection. Other models are not reserved between builds.

The official v1.7 points lists include twelve Forge World entries with no edition assigned in the secondary export. Check the current profiles for the Ares, Orion, Grey Knights Thunderhawk, Chaos Acastus, Cerastus and Questoris variants and War Dog Moirax before play. Automatic checks compare points and attachment lists. They cannot confirm every profile or rules interpretation.

The library uses the 30 December 2026 11th Edition snapshot powered by Wahapedia. On the desktop build, at startup and before PDF export, the local server checks the Warhammer Community download index, known official PDF contents, official points service availability and secondary price, detachment and stratagem files. Results are cached for one hour. Check again has a one-minute cooldown. The first check may download over 100 MB. The server sends only public file requests to the publishers. No roster or pasted text is sent to them. If all sources are offline the app displays a dated previous result when available. Run python src/checks.py in the app folder to refresh that local cache separately. A changed source is flagged for review, never silently installed.

PDFs remain drafts. The public points service may refuse access. The Custodes Codex, later publications at new URLs, exact physical equipment, some special options and event-specific requirements require manual confirmation. Supported packages are a subset of possible builds. The app supports the 65 indexed detachments, one Leader and one Support per bodyguard and up to three copies of a repeatable Upgrade. Each attached formation can take one enhancement including upgrades. It is an unofficial player aid. Art is illustrative and AI-generated. The illustrated PDF renderer, local data, unit art and font licenses are included. External official source books remain linked. No Codex account or API key is required.

The hosted mobile builder uses the bundled snapshot and provides links for manual verification. A successful connection does not verify that your list matches the current official app.

For developers, install src/engine/requirements.txt and run python tests/verify.py to exercise the builder and check example PDFs.

Check [Warhammer Community downloads](https://www.warhammer-community.com/en-gb/downloads/warhammer-40000/) and the current official app for updates. Agree on event rulings with your opponent before deployment.

---

Related guide · [Contributing](Contributing.md) · [All topics](Home.md)
