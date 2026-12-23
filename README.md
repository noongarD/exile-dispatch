# Exile Dispatch

Fan-made companion site for **Path of Exile 2** 1.0, built for the Exile Dispatch YouTube and TikTok channels:
an interactive passive tree planner, a wiki, guides, trivia and build pages.

> Status: live prototype. Launch coverage draws on GGG's patch notes and announcements.
> The build guide index links to poe.ninja league data and third-party guides. In-house drafts live in `_drafts/` (not published on the site) pending in-game testing.

## What it does

- **Passive tree planner.** Pan and zoom, click to allocate a path from the class start, search nodes by name or effect,
  per-class ascendancy picker, summed effects, a shareable link (state lives in the URL hash), keyboard controls.
- **Wiki.** Classes and a searchable passive index. Each node has a shareable page keyed by its game ID,
  with effects, links to neighboring nodes, and unlock requirements where the export provides them.
- **Videos.** Cards link to the channel's Polish TikTok videos, with thumbnails hosted on the site, plus links to the longer English YouTube videos.
- **Patch news.** Launch coverage and post-launch fixes up to 1.0.0c, with links to GGG's notes.
- **Guides and trivia.** Short guides with a patch number and source each, plus film links once a film is published.
- **Cheat sheets for new players.** Campaign rewards checklist (saved only in the browser), currency items,
  a searchable gem list, first trials and maps, and copy-ready phrases for the in-game search fields
  (not tested in game).
- **Site search.** One field on `szukaj.html` searches the guides, questions, builds, gems, passive tree keystones and notables,
  glossary and videos. It runs in the browser; the planner's "basics" articles and the roadmap page are not indexed.
- **Starter builds.** Each of the four starter cards links to a Path of Building 2 code on pobb.in by another author
  (credited on the card, not tested in game).
- **Static site.** No framework, external fonts or tracking.

## Stack

HTML, CSS, JavaScript (Canvas 2D) · Python 3 and Pillow for the asset build · no server code

## How it works

| Piece | Source |
|---|---|
| Passive tree and wiki data | Official passive tree export from Grinding Gear Games, `data/ggg-export/data.json` (version 1.0.0) |
| Icons | Read offline from the author's local game installation and packed into sprite sheets by `tools/build_assets.py` (see [NOTICE.md](NOTICE.md)) |
| Gem list | [Path of Building Community](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2) data (MIT) with our own Polish descriptions, built by `tools/build_gems.py` |

The 1.0.0 tree reuses existing atlas icons where the official icon path matches. New build links store stable
game IDs, while older links use a compatibility map from the 0.5.5 planner.

## Live page

https://noongard.github.io/exile-dispatch/ (GitHub Pages, served from `main`).

## Run it locally

`python -m http.server 8777` in the repository folder, then open `http://127.0.0.1:8777/index.html`.

To refresh the generated files (`tree-data.js`, `img/`) from your own game install:
extract the tables and icons (for example with [pathofexile-dat](https://github.com/SnosMe/poe-dat-viewer)),
`pip install pillow`, then `python tools/build_assets.py <extract-folder> .` and `python tools/build_node_details.py`.

## Refreshing the data

`python tools/check_export.py` checks whether GGG published a newer tree export. Steps are in [tools/REFRESH.md](tools/REFRESH.md).

## Roadmap

Tracked in [issues](https://github.com/noongarD/exile-dispatch/issues). Short version: refresh data after 1.0,
real builds, guides and trivia with sources, remaining wiki sections, planner polish, accessibility pass.

## Legal

This product isn't affiliated with or endorsed by Grinding Gear Games in any way. Path of Exile is a trademark of
Grinding Gear Games. See [NOTICE.md](NOTICE.md). No ads, no sales, no donations on the site.
