# Exile Dispatch

Fan-made companion site for **Path of Exile 2** 1.0, built for the Exile Dispatch YouTube and TikTok channels:
an interactive passive tree planner, a small wiki, guides, trivia and build pages in one static page.

> Status: working prototype (a "mockup"). Guides and builds are placeholders until they are
> checked in the game after the 1.0 launch on 11 December 2026.

## What it does

- **Passive tree planner.** Pan and zoom, click to allocate a path from the class start, search nodes by name or effect,
  per-class ascendancy picker, summed effects, a shareable link (state lives in the URL hash), keyboard controls.
- **Wiki.** Classes, active skills, keystones and notables, all built from the same data as the tree.
- **Guides, trivia and builds.** Content plan that follows the videos on the channels.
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

## Roadmap

Tracked in [issues](https://github.com/noongarD/exile-dispatch/issues). Short version: refresh data after 1.0,
real builds, guides and trivia with sources, remaining wiki sections, planner polish, accessibility pass.

## Legal

This product isn't affiliated with or endorsed by Grinding Gear Games in any way. Path of Exile is a trademark of
Grinding Gear Games. See [NOTICE.md](NOTICE.md). No ads, no sales, no donations on the site.
