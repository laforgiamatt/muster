[Handbook](Home.md) / **Reference and maintenance**

## Automated checks

Open [Official points and rules](https://github.com/laforgiamatt/muster/actions/workflows/official.yml) and choose a run to read the summary. The daily run is scheduled for 09:17 UTC. Maintainers can select **Run workflow → main** to repeat it. Relevant pushes also trigger a comparison.

- The workflow checks active units against the English faction tables, including Legends, up to six copy tiers, paid equipment, supported Leader pairings, detachment points, Force Dispositions and enhancement costs. Black Legion uses Chaos Space Marines. Drukhari allies use Aeldari.
- It checks the official downloads directory for replacement links and compares PDF hashes for the core rules, universal updates, event companion and available faction packs. An unchanged hash cannot validate the interpretation of a rule. The Custodes Codex still requires manual review.
- Scheduled and manual runs also compare the published model names and IDs in the app and account service. On main, these checks wait up to 20 minutes for the same revision of Pages to publish. No player information is requested.

Slow or unreadable tables get up to three attempts in fresh browser contexts. A difference or incomplete check fails the run and opens or updates one review issue. The next complete clean main run closes it. Download **official-comparison** within 30 days for the detailed JSON. Review published changes against the official app and update the data, checks and source baselines together in a PR. A site outage or changed layout requires a retry or parser fix. The workflow never replaces prices automatically.

## Check a roster before play

1. Open the [official Munitorum Field Manual](https://40k-rules.warhammer-community.com/en). Select **Faction Points** and your faction. For Black Legion, use Chaos Space Marines. Check an allied Dreadblade under Chaos Knights.
2. Match each unit to its model count. Check the price for each additional copy, paid equipment and enhancements. Compare each line before comparing the total. A shared Rhino can have a different price in each army.
3. Build the same list in the current Warhammer 40,000 app. Copy its text export and open **Rules & points check** in Muster. Paste the text under **Compare official app costs** and select **Compare roster**. Repeat after changing the roster.
4. Resolve differences against the current official entry and your event pack before play. The comparison checks names and point totals. It cannot certify weapons, attachments or list legality.

## Read the status

| Message | What to do |
| --- | --- |
| Page reachable | Open the faction page and compare prices. A successful HTTP request confirms access only. |
| Matches saved file | The checked document matches the bundled copy. Check the publisher’s update log for newer publications at other URLs. |
| File changed | Review the current document for changes affecting your roster. Muster retains its bundled data. |
| HTTP 403 or unavailable | Open the official page in a regular browser or use the current official app. An access error tells you nothing about the price. |
| Cached result | Check the timestamp. Desktop checks normally reuse results for an hour. Use **Check again** after the one-minute cooldown. |

The hosted phone edition uses bundled prices and links to the official sources. Desktop checks public source availability and document contents. Neither sends your roster to the publisher.

## Official faction links

These examples show the first-copy base cost in the official v1.7 tables on 1 January 2027. Use the links for current prices.

| Muster army | Official table | Example | Points |
| --- | --- | --- | ---: |
| Adeptus Custodes | [Adeptus Custodes](https://40k-rules.warhammer-community.com/en/adeptus-custodes) | Trajann Valoris | 280 |
| Grey Knights | [Grey Knights](https://40k-rules.warhammer-community.com/en/grey-knights) | Castellan Crowe | 105 |
| Thousand Sons | [Thousand Sons](https://40k-rules.warhammer-community.com/en/thousand-sons) | Magnus the Red | 440 |
| Black Legion | [Chaos Space Marines](https://40k-rules.warhammer-community.com/en/chaos-space-marines) | Abaddon the Despoiler | 300 |
| Chaos Knights | [Chaos Knights](https://40k-rules.warhammer-community.com/en/chaos-knights) | Knight Desecrator | 350 |

**Example with repeat costs.** Two Allarus Custodians cost 180 points in the first and second units. The third unit of two costs 210. Three such units total 570 points before upgrades.

## Drukhari review on 2 January 2027

Muster 3.7.1 was checked against the official v1.7 [Drukhari and Aeldari tables](https://github.com/laforgiamatt/muster/actions/runs/53258770293), including [allied Legends](https://github.com/laforgiamatt/muster/actions/runs/53258860405). The listed prices for 46 entries, four paid weapon options and 30 enhancements matched. All nine detachment costs and Force Dispositions matched. The official Voidscarred table lists only 5 and 10 models. See the [Drukhari guide](Drukhari.md) for intermediate sizes and the starting Pain token calculation.

[Drukhari Leader permissions](https://github.com/laforgiamatt/muster/actions/runs/53259129396) and [allied Leader permissions](https://github.com/laforgiamatt/muster/actions/runs/53259025781) include additional bodyguards with Legends enabled. This was a one-time comparison. Check later revisions before play.

## What the runner verified

On 1 January 2027, [a temporary GitHub Actions run](https://github.com/laforgiamatt/muster/actions/runs/53219320540) received HTTP 200 using both Muster’s request and Chrome. Chrome loaded the v1.7 prices for all five factions. Another network returned HTTP 403 on the same index. Your local connection can give a different result.

All 47 collection entries matched the published base prices, including size and repeat tiers. The [Custodes follow-up](https://github.com/laforgiamatt/muster/actions/runs/53219674654) found the 230-point **Venerable Land Raider** under **Legends**. Check your event rules before fielding it. The [comparison](https://github.com/laforgiamatt/muster/actions/runs/53219417387) covered base unit prices by model count and repeat tier. It tested the price lookup for copies one through six independently of whether a given list can include that many copies.

This one-time check left the 30 December 2026 snapshot unchanged. Paid options, enhancement costs, attachment legality, rules updates and event restrictions still need separate review.

---

[Rules sources and limitations](Rules-and-collection.md) · [All topics](Home.md)
