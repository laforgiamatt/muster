[Handbook](Home.md) / **Reference and maintenance**

## Write the guide with the change

The reviewed Markdown in [docs/wiki](https://github.com/laforgiamatt/muster/tree/main/docs/wiki) is the source for the published wiki. Edit it in the same pull request as the feature. Direct edits to managed wiki pages can be replaced by the next publication.

1. Update the instructions whenever a button, limit, default, file format, account flow or storage behaviour changes. Give a distinct task its own page when a reader might look it up independently.
2. Start with the task, identify the exact control names and give a way to verify success. Include a likely failure and a safe recovery path. Keep examples fictional and remove private codes.
3. For a new page, use a short hyphenated filename and add links in both `Home.md` and `_Sidebar.md`. Use relative Markdown links such as `[Scoring](Scoring.md)`. Check any affected README links.
4. Run the checks from the repository root. Review the generated diff and commit the relevant pages with the feature.

```sh
python scripts/wiki.py --refresh
python scripts/wiki.py
git diff -- docs/wiki
```

The refresh command updates only the marked tables on the five army pages. The check detects missing local destinations, unlisted topics and stale faction tables. It cannot verify prose or external rules. Test the instructions as a new player.

## Publication

The handbook workflow checks pull requests. On main it renders wiki links and publishes changed Markdown pages through the wiki repository. The publish job runs only after the check succeeds. It preserves unrelated files. Review renamed or retired pages separately so old bookmarks have a useful destination.

If publication fails, inspect the **Muster handbook** run, fix the cause and rerun it. With write access, a maintainer can also render into a fresh clone of the wiki and review the diff before pushing.

```sh
git clone https://github.com/laforgiamatt/muster.wiki.git ../muster-wiki
python scripts/wiki.py --output ../muster-wiki
git -C ../muster-wiki status --short
git -C ../muster-wiki diff
```

---

Related guide · [Rules sources and limitations](Rules-and-collection.md) · [All topics](Home.md)
