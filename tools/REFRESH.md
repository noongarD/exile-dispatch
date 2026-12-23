# Refreshing the data after the 1.0 export

The tree layout comes from GGG's public export (`grindinggear/poe2-skilltree-export`, `data.json`).
Names and icons come from the author's own game install. The gem list comes from Path of Building Community
(MIT license) plus our own Polish descriptions. Nothing here runs by itself.

1. `python tools/check_export.py` tells you if a newer export exists (exit code 10 = yes).
2. Download the new `data.json` from a tagged release into a temporary file. To reuse matching
   icons from the current atlas, run `python tools/refresh_tree.py <downloaded-json> <version> <commit>`
   before replacing any existing data. The script updates the source, version and both site datasets.
3. If refreshed icons are available, extract the game tables and icons from the local install (for example with pathofexile-dat),
   then run `python tools/build_assets.py <extract-folder> .` (needs `pip install pillow`).
   Run `python tools/build_node_details.py` from the repository root to regenerate the wiki metadata.
4. Open the page locally and check every class, a saved 0.5.5 link and a newly shared stable-ID link.
   Verify that missing nodes are reported, PoB2 import works and a wiki page shows its unlock condition.
5. Update the version notes and script query parameters in `planer.html` and `wezel.html`.
   Confirm the point limit in game before changing the text about it.
6. Commit and push to `main`. The page republishes in about a minute.

## Gem list

1. Download [PathOfBuilding-PoE2](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2) into a folder outside
   this repository. The script only reads its data files as text.
2. Run `python -I tools/build_gems.py <PathOfBuilding-PoE2>/src/Data . --date YYYY-MM-DD`. A new gem without a Polish
   description stops the build: add a line to `tools/gems_pl.tsv`.
3. Update the date and script query parameter in `gemy.html`.

## Weekly: dated numbers and videos

Build shares, the tier list and the video list are dated snapshots. Nothing updates them by itself.

1. In `buildy-1-0.html`, compare the ascendancy share on each build card and the character total
   with poe.ninja (Conquerors Softcore builds), then update the values and the read date.
2. Compare the tier list in the same file with Maxroll's League Starter Tier List and update its date.
3. Add newly published videos to `videos-data.js` (entry, thumbnail in `img/shorts/`, `updatedAt`).
   Scheduled videos wait until they are public.
4. Run `python -m unittest discover -s tools -p "test_*.py"` and `python tools/validate_site.py .`,
   then commit and push.
