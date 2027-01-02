[Handbook](Home.md) / **Reference and maintenance**

## Model database

The bundled 11th Edition index in `src/engine/references/catalog.json` holds datasheets and rules keyed by ID. The library manifest `model-library-11.json` lists supported sheets. A faction marked `referenceOnly` is available for collections and rules without entering the roster planner. Personal and group quantities do not belong in either file.

For a proposed unit, add its numeric datasheet ID to the faction’s **pending** array. Pending IDs stay out of search and generated lists. Before moving an ID to **armies → datasheets**, verify its faction, rules, points, legal sizes, equipment, Leader options and artwork. Update the hosted collection mapping, preserve earlier inventories and test mobile, desktop and PDF output. For a new faction, also add its detachment support and presentation details. An indexed datasheet alone does not make a unit playable.

## What the app checks

See [Check official points](Checking-points.md) for faction links, pricing examples and instructions for comparing an app export.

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

The library uses the 30 December 2026 11th Edition snapshot powered by Wahapedia. On the desktop build, at startup and before PDF export, the local server checks the Warhammer Community download index, known official PDF contents, official points service availability and secondary price, detachment and stratagem files. Results are cached for one hour. Check again has a one-minute cooldown. The first check may download over 100 MB. The server sends only public file requests to the publishers. No roster or pasted text is sent to them. If all sources are offline the app displays a dated previous result when available. Run python src/checks.py in the app folder to refresh that local cache separately. A changed source is flagged for review, never silently installed.

PDFs remain drafts. The public points service may refuse access. The Custodes Codex, later publications at new URLs, exact physical equipment, some special options and event-specific requirements require manual confirmation. Supported packages are a subset of possible builds. The app supports the 109 indexed detachments, one Leader and one Support per bodyguard and up to three copies of a repeatable Upgrade. Each attached formation can take one enhancement including upgrades. It is an unofficial player aid. Art is illustrative and AI-generated. The illustrated PDF renderer, local data, unit art and font licenses are included. External official source books remain linked. No Codex account or API key is required.

The hosted mobile builder uses the bundled snapshot and provides links for manual verification. A successful connection does not verify that your list matches the current official app.

For developers, install src/engine/requirements.txt and run python tests/verify.py to exercise the builder and check example PDFs.

Check [Warhammer Community downloads](https://www.warhammer-community.com/en-gb/downloads/warhammer-40000/) and the current official app for updates. Agree on event rulings with your opponent before deployment.

---

Related guide · [Contributing](Contributing.md) · [All topics](Home.md)
