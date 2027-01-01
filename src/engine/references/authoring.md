# Field manual authoring guide

## Quick start

The user can simply attach a list and request a field manual. The agent prepares the files below. For a runnable, illustrated example, install the requirements in a Python 3.11+ environment and run these commands from the installed skill directory. Choose writable output folders.

```sh
python -m pip install -r requirements.txt
python scripts/manual.py examples/nec.json work/salt-meridian.pdf
python scripts/audit.py work/salt-meridian.pdf
python scripts/manual.py examples/necrons.txt --prepare work/import
python scripts/manual.py work/import/roster.json work/first-proof.pdf --draft
```

The first build uses a fully authored example. The second path imports an unedited list, resolves matches, inventories sources and assigns art paths. Complete the resulting JSON and run the normal build and audit. The renderer never calls a paid service. It will not silently publish a missing picture, missing story, missing briefing or absent faction tracker. A proof may contain explicitly labelled placeholders. An ambiguous unit or wrong-edition export still needs resolution before a proof can be built.

Read [the plain export](../examples/necrons.txt) next to [its finished project](../examples/nec.json). Other finished examples cover [three detachments and an upgrade](../examples/ac.json), [repeat squads](../examples/gk.json), [an allied Knight](../examples/bl.json) and [casters](../examples/ts.json). These are input fixtures. They preserve selected or open options and the dated project notes. Start a fresh army from its own export.

## Roster contract

Use UTF-8 JSON. Quoted identifiers preserve leading zeros. Use whole numbers for points, quantities and DP. Paths resolve relative to the input JSON unless marked as package assets.

| Field | Meaning |
|---|---|
| edition, faction, faction_id | Numeric 11, display name and canonical code. Use a new code with sourced custom records for missing releases. |
| title, series, palette | Short title, optional series and optional pair of dark #RRGGBB colours for ink and accent. |
| format, points, models | Battle size, exact roster total and total actual models or swarm bases. Strike Force and Incursion have built-in Core 25 checks. |
| warlord, disposition | Unit ID and selected Force Disposition. Use Open choice for a genuinely pending selection. |
| as_of, source, sources | ISO date, provenance in plain language and additional reference cards. State unverified values and source conflicts. |
| detachments | List of objects with name and dp. A complete profile may replace a missing or out-of-date detachment. |
| units | One record for each roster entry, before attachments. Order controls the file numbers. |
| briefing, story | Tactical overview and a list of scenes with title, text, optional art and optional after for an explicit rules connection. |
| cover, credits | Art specification and credit for original or supplied images. A matched Warlord image is the fallback cover. |
| rules, army_rules | Supplemental cards, or a complete replacement for auto-collected army rules. Use the latter for corrected rules and include all active abilities. |
| chapters, map, trackers | Supplemental sections, measured board and army-specific forms. |
| limits | Only for another verified format or explicit narrative exception. Supply points, dp, enhancements, copies, reserves and a source explanation. Check other format-specific restrictions independently. |

Each unit needs id, name, models and base. The base excludes the paid enhancement. Supply gear as a list of strings with per-model quantities. If a choice is open, name that choice in gear or set equipment_open true. Set datasheet for a custom display name and sheet_id for an exact match. For an ally set allied true and the unit’s own faction_id. Explain its permissions in ally_rule. Assign joins to the bodyguard ID only when the player declared the formation. Use reserve, must_lead, barred, support, epic, character, dedicated and battleline for verified flags. A support entry must attach. Custom exceptions affecting attachments need an attachment_source explaining the permission. A price_source can document a verified paid option, different tier or official price missing from the snapshot.

Enhancement is an object under its unit. Supply name, points, upgrade and unique. For example, a unit priced at 260 with a 30-point upgrade has base 230 and enhancement.points 30. A text export is assumed to include the enhancement in the parent price. Confirm that convention. A supplied enhancement.profile must include name, cost as a string, description and the full applicable eligibility text.

Supply weapons as an exact list of equipped profile names. Include alternate attack modes for the selected weapon. Omission displays all available profiles with a library label. Remove unused optional abilities with exclude_rules, an exact list of rule names. Never hide a mandatory drawback. Use lore, note, notes and art per unit. A notes array accepts reference cards. Preserve the distinction between a model and a unit. A single model keyword does not apply to every model.

## Art and fiction

1. Plan a consistent colour key, lighting and point of view. Inspect the references. Match the correct chapter, armour era, weapons, squad variant, weapon mount, silhouette and allied insignia.
2. Use a square cover with a readable central silhouette and clear outer margin. Use square portraits with head and signature gear within the inner 80%. For two scenes use separate wide images around 2.5 to 1 or inspect a clipped art area carefully. Keep text, captions and stat lines out of the paintings.
3. Generate missing art through the host’s image tool. A useful prompt is “Original grim military science-fiction oil illustration of [exact unit] of [force]. [Loadout and livery]. [Action, setting, colour key]. Single clear silhouette, crisp focal detail, painterly distance, no writing, labels, watermarks or border.” For sheets, request an equal 2 × 2 grid of four individual compositions in reading order. Check every cell. Recreate mismatches individually. Never use a map painting as a measurement diagram.
4. Save the returned images under the project’s art folder. Reference the actual extension. The renderer places a complete image or clips directly to a cell. An art object uses file for a supplied image or asset for a bundled file, grid as [columns, rows], cell as a zero-based reading-order index and focus as [horizontal, vertical] in the range 0–1. Focus selects where to crop excess width or height. For example, `{"file":"art/squad.png","grid":[2,2],"cell":2,"focus":[0.5,0.32]}` selects the lower-left portrait. Use a plain relative path for a single image.
5. Write the fiction from a new viewpoint. Anchor it in a decision faced by the named force. Use a material detail, a reversal and a consequence. Carry an object or phrase into the second scene. Avoid invented official outcomes. Aim for 110–150 words per scene and 30–55 words of background per unit. Use the play note for an actual choice and timing window. The roster determines equipment even when the painting is illustrative.

## Filling rules gaps and updating the index

Use `python scripts/find.py --type factions` for counts. Search a name, ID or faction. Use `--full` to see complete records. Inspect source_id, version, edition, model restrictions, keywords, separate options and references to other sections. Include all applicable supplemental tables. Some faction mechanics, chapter limits, allies and cross-references are absent from the CSV or incomplete after conversion to plain text.

For a datasheet outside the export, attach a profile object to the unit. Copy the structure of an indexed record from `python scripts/find.py 000000523 --full` and fully replace its contents with the verified data. Give it an original unique string id, faction_id, link, name, role, profiles, keywords, weapons, rules and any applicable leaders, damaged_description, damaged_w, transport, options and loadout. A model profile uses name, M, T, Sv, inv_sv, W, Ld, OC, base_size and any saving-throw restriction in inv_sv_descr. A weapon uses name, range, A, BS_WS, S, AP, D and description. Use strings for numeric characteristics. A rule uses name, description, type, optional model and parameter. Types Faction and Core have special placement. Keywords use keyword, optional model and is_faction_keyword as a string. Set a custom sheet’s art explicitly so a different archived unit cannot be picked. Use an official source card and note the access date.

Use detachment.profile for a new or corrected detachment. Set name, faction_id, dp, force_disposition as comma-separated text, link, restrictions, rules, stratagems and enhancements. Each Stratagem needs name, cp_cost, turn and description containing the exact timing, target, effect and restrictions. Check timing text in full even if a separate phase value is present. Look up a complete example with `python scripts/find.py "Awakened Dynasty" --type detachment --full`.

For a bulk refresh, obtain the current 11th Edition pipe-delimited CSVs from the [Wahapedia data export](https://wahapedia.ru/wh40k11ed/the-rules/data-export/). Preserve the original files. Run `python scripts/catalog.py DIRECTORY candidate.json` and use `--catalog candidate.json` for preparation and the build. The compiler expects Factions, Source, Abilities, Datasheets, Datasheets_models, Datasheets_models_cost, Datasheets_wargear, Datasheets_keywords, Datasheets_unit_composition, Datasheets_options, Datasheets_abilities, Datasheets_leader, Detachments, Detachment_abilities, Stratagems, Enhancements and Last_update with .csv extensions. Check removed IDs, changed points and attachment rules. Revalidate bundled portrait IDs before replacing the index. Recheck the effective official texts independently. Refreshing the catalog does not alter core summaries, event scoring, named case rulings or tracking forms. Review those separately before changing seasons.

## Extensions

A card uses name, text, optional meta and optional source URL. A chapter uses title, caption, optional art, text, items for cards, and optionally a table with head, rows, widths adding to 536 points and numeric z for type size. A tracker uses title, a short instructions string and one to six columns. Each creates a separate five-round form. Use extra trackers for army resources, cast results, choices, individual secondary caps and scenario scores. These are standard AcroForms with manual arithmetic. No JavaScript or internet connection is needed to fill them.

Use map only when dimensions and placements are known. It takes title, caption, size [width, height] in inches, a positive integer grid step named step, source URL and legend. Origin is the lower left. Each zones entry has an array of [x,y] vertices named points and a light hex color. Each terrain object uses box [x,y,width,height], an optional short label and optional color. Each objectives object uses at [x,y] and label. Objective symbols are diagram markers. Use the mission for physical marker dimensions. Omit map to obtain a blank 60 × 44 planning grid. For a campaign, verify side orientation, scoring clocks, caps, exceptions and objective identifiers across every associated PDF. Keep supplements explicitly scoped.

## Publication checks

Validate totals independently, look for missing lines after extraction and inspect the actual rendered file. Check each image, rule continuation and source link, including legends, units with long profile names, repeats, transports and allies. A successful audit verifies file structure and saved values. It cannot establish rules accuracy, gameplay balance or image identity. The five fixtures and the broader layout tests are regression coverage. They do not prove every combination. For custom game sizes, unusual keywords or updated event rules, adapt the affected summaries and score forms in the working copy of scripts/chapters.py.
