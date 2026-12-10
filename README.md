# Exile Dispatch

Fan-made companion site for **Path of Exile 2** 1.0, built for the Exile Dispatch YouTube and TikTok channels:
an interactive passive tree planner, a small wiki, guides, trivia and build pages in one static page.

> Status: live prototype. Guides come from the official 1.0.0 patch notes and are marked "to verify in game".
> Builds are not published: drafts live in `drafts/` and stay off the site until tested in the game (1.0 launch: 11 December 2026).

## What it does

- **Passive tree planner.** Pan and zoom, click to allocate a path from the class start, search nodes by name or effect,
  per-class ascendancy picker, summed effects, a shareable link (state lives in the URL hash), keyboard controls.
- **Wiki.** Classes, keystones and notables, built from the same data as the tree (the skills tab is hidden until its data is checked).
- **Shorts.** Cards linking to the channel's published Shorts, with thumbnails hosted on the site (no request to YouTube until you click).
- **Guides and trivia.** Short guides with a patch number and source each, plus film links once a film is published.
- **Plain static page.** One `index.html`, no framework, no external fonts, no tracking.

## Stack

HTML, CSS, JavaScript (Canvas 2D) · Python 3 and Pillow for the asset build · no server code

## How it works

| Piece | Source |
|---|---|
| Node positions and connections | Official passive tree export from Grinding Gear Games, `data/ggg-export/data.json` (version 0.5.5) |
| Icons, names, gems, ascendancy names | Read offline from the author's local game installation and packed into sprite sheets by `tools/build_assets.py` (see [NOTICE.md](NOTICE.md)) |

The export is older than the game tables, so a few nodes can differ. The page says so, and the data is meant to be
refreshed after the 1.0 launch.

## Live page

https://noongard.github.io/exile-dispatch/ (GitHub Pages, served from `main`).

## Run it locally

`python -m http.server 8777` in the repository folder, then open `http://127.0.0.1:8777/index.html`.

To refresh the generated files (`tree-data.js`, `gems-data.js`, `img/`) from your own game install:
extract the tables and icons (for example with [pathofexile-dat](https://github.com/SnosMe/poe-dat-viewer)),
`pip install pillow`, then `python tools/build_assets.py <extract-folder> .`.

## Refreshing the data

`python tools/check_export.py` checks whether GGG published a newer tree export. Steps are in [tools/REFRESH.md](tools/REFRESH.md).

## Roadmap

Tracked in [issues](https://github.com/noongarD/exile-dispatch/issues). Short version: refresh data after 1.0,
real builds, guides and trivia with sources, remaining wiki sections, planner polish, accessibility pass.

## Legal

This product isn't affiliated with or endorsed by Grinding Gear Games in any way. Path of Exile is a trademark of
Grinding Gear Games. See [NOTICE.md](NOTICE.md). No ads, no sales, no donations on the site.
