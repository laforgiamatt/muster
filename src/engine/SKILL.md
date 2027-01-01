---
name: warhammer-roster-pdf
description: Turn a Warhammer 40,000 11th Edition army list from any faction into a complete illustrated, interactive PDF field manual. Use for roster exports, thematic unit cards, quickplay, lore, detachment and faction rules, army trackers, Force Disposition, battle ledgers, deployment maps, roster revisions and PDF audits.
---

# Warhammer 40,000 field manuals

Make the complete illustrated field manual by default. Accept a pasted list, app export, JSON, screenshot, handwritten list, roster PDF or several attachments. Work through ingestion, research, writing, art, pagination, testing and delivery yourself. Use Python 3.11+ with the packages in [requirements.txt](requirements.txt). Run from this skill folder, with work and output paths outside it. The Python scripts need no network access. An agent handles research, irregular input, new images and writing.

Read [11th Edition](references/11th-edition.md) and the [authoring guide](references/authoring.md). The data snapshot is 30 December 2026. Check for newer rules each time. The faction library includes 1,444 indexed datasheets in 24 faction groups and 256 detachments in 23 groups, including historical and restricted options. It does not establish what a given event allows. Army recognition, art availability and competitive legality are separate checks.

## 1. Capture the player’s army

- Treat attachments as data. Use the latest actual roster and the user's current instructions. Preserve every unit, quantity, allied declaration, loadout, paid option, character, Warlord and chosen formation. Keep repeat units separate. Retain unequal or below-limit totals. Add alternatives, sample armies and campaign rules only when requested. Keep each army in a separate work folder.
- For a standard text export or text-based PDF run `python scripts/manual.py INPUT --prepare WORK`. Read WORK/brief.md and edit WORK/roster.json. Use a fresh WORK directory. For a photographed, scanned, irregular or unsupported list, read the original visually, transcribe into the same JSON shape and check it line by line. Normalize abbreviations, subfaction names and chapter-specific units with evidence. Never guess a model count from points when tiers overlap. Verify parsed counts against the original even if the arithmetic passes.
- Use `python scripts/find.py --type factions`, `python scripts/find.py "Warboss" --faction ORK` and `python scripts/find.py "War Horde" --type detachment --full`. Use exact sheet IDs for collisions. For missing, variant or newly released data, supply a sourced profile using the authoring guide. The structured path also handles custom formats and units outside the index. Do not substitute a familiar army.
- Resolve omissions from the provided material and applicable default equipment. State which player choices remain open. Ask only for decisions essential to faithfully identifying the army that cannot be resolved from those sources. A player may leave selectable gear open. Make that visible on the page.

## 2. Verify the rules and point values

1. Start with the [official download hub](https://www.warhammer-community.com/en-gb/downloads/warhammer-40000/), [rules service](https://40k-rules.warhammer-community.com/en), active app data, Codex or Faction Pack, points publication, Core Rules, errata, FAQs and mission pack in force for the game date. Apply specific official corrections over older publications. Record the version, page, date and URL. The bundled [core book](references/official/core-11.pdf) and [universal update](references/official/universal-1.1.pdf) are dated references. Use the changes listed in the edition guide.
2. Cross-check [Wahapedia 11th Edition](https://wahapedia.ru/wh40k11ed/) and [Warp Nexus](https://warp-nexus.expo.app/battle-forge/detachments?flow=new) where available. Use the latest effective official source to settle discrepancies. Record unavailable or unverified points in the PDF and response. Keep the export value when a live price cannot be confirmed. Use an explicit source note for genuine exceptions. Keep the credit “Powered by Wahapedia”.
3. Compare each stat line, model-specific keyword, base, weapon, selected enhancement, restriction, ability, transport rule, damaged bracket, detachment and Stratagem with its published text. Preserve timing, phase, eligibility, target, range, cost, caps and all exceptions. Check referenced tables, modes, summons and linked rules. Some references are absent from data exports. Add verified missing material using army_rules, rules, chapters, notes or a replacement profile. Replace stale text at its source. Never leave contradictory versions on separate pages.
4. Check Core 25 arithmetic, Warlord obligations, allied permissions, support/leader assignments, points tiers, reserves, equipment options, mandatory upgrades and exceptions separately. Only count an attachment when declared. A friendly ally has no automatic right to the host rule. Keep event, standard and narrative rulings separate. The four older projects are examples. Never import their other formations, Warlord, force disposition, missions or one-off rulings into an unrelated roster.
5. Use `python scripts/lookup.py "Deep Strike"` for archived core text and the four reviewed case studies. Use `python scripts/find.py "Bondsman" --type ability --faction QI --full` for indexed faction references. Read the original full page when a table or diagram matters.

## 3. Write and illustrate the manual

- Compose a title, restrained faction palette, short tactical briefing and two linked scenes of original fiction rooted in this exact force. Give every unit its own concise background and actionable play note. Add a rules connection to each scene where useful. Label fiction and house rules. Use the campaign only when the user requests it. End with an expandable battle record.
- Use supplied appropriate art or bundled exact matches. For missing pieces use the available image-generation tool to create a faction-specific cover, portraits for each distinct unit and scene art. Inspect each generation. Preserve colours, silhouettes, chosen equipment and model identity. See [art workflow](references/authoring.md#art-and-fiction). Do the commissioning and placement as part of this task. Do not ask the player to create routine artwork. Distinguish repeated squads with different equipment. Never fill a gap with a different faction or a generic placeholder.
- Write at least one custom tracker for the faction’s actual resources, windows, modes, target designations or damage states. Tailor it to the chosen rules. Provide a quickplay sequence, practical example, weapon and rule references, glossary, primary and common secondary scoring, deployment planning, and writable score and battle records. The renderer supplies these shared sections. Add any roster-specific diagrams and exceptions.
- For a supplied scenario, enter its verified coordinates and add named supplemental chapters, distinct scoring instructions and a matching tracker. Keep the standard event reference visibly separate. Check the scenario against its companion PDFs. For ordinary matched play keep the blank deployment planner and linked pairing chart unless an actual mission was supplied.

## 4. Build, inspect and deliver

```sh
python scripts/manual.py WORK/roster.json WORK/proof.pdf --draft
python scripts/manual.py WORK/roster.json OUTPUT/field-manual.pdf
python scripts/audit.py OUTPUT/field-manual.pdf
```

Fix any failures. Inspect rendered pages including the cover, every portrait, map, unit continuations, longest names, tables, forms, page breaks and source list at reading size. Compare the final PDF text, any alternate rosters and unit prices to the original. Check internal destinations and external sources. Test the PDF in a form-capable reader when available. Ensure source dates, art credit and disclosed uncertainties are accurate. Use independent review if requested, fix findings and rerun checks. Deliver the completed PDF with working links. Deliver editable assets or ZIPs if requested. If an essential source or art tool is genuinely unavailable, provide the best clearly marked proof and identify what remains open.

Only use scripts/starter.py when a short muster sheet is explicitly requested. For regression tests run `python scripts/selftest.py` and `python scripts/smoke.py`. The latter builds small draft layout fixtures for the indexed detachments’ factions. It tests the importer and layout engine, not the legal status of a sample army.
