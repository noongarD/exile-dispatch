# Refreshing the data after the 1.0 export

The tree layout comes from GGG's public export (`grindinggear/poe2-skilltree-export`, `data.json`).
Names, icons and gems come from the author's own game install. Nothing here runs by itself.

1. `python tools/check_export.py` tells you if a newer export exists (exit code 10 = yes).
2. Download the new `data.json` from that repo into `data/ggg-export/data.json`
   and write the new version and short commit id into `data/ggg-export/VERSION` (two lines).
3. Extract the game tables and icons from the local install (for example with pathofexile-dat),
   then run `python tools/build_assets.py <extract-folder> .` (needs `pip install pillow`).
   Run `python tools/build_node_details.py` from the repository root to regenerate the wiki metadata.
4. Open the page locally and check: every class loads, a saved link still opens, the PoB2 import works,
   and a wiki page shows its unlock condition and the new export version.
5. Replace "0.5.5" in `index.html` (the version note and the footer) with the new version.
   Confirm the point limit in game before changing the text about it.
6. Commit and push to `main`. The page republishes in about a minute.

Status on 2026-12-11: the repo still shows 0.5.5 (last change 2026-09-04), so there is nothing newer yet.
