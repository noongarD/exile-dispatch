# Exile Dispatch

Fan-made companion site for **Path of Exile 2** 1.0, built for the Exile Dispatch YouTube and TikTok channels:
an interactive passive tree planner, a small wiki, guides, trivia and build pages in one static page.

> Status: working prototype (a "mockup"). Not hosted. Guides and builds are placeholders until they are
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
| Icons, names, gems, ascendancy names | Read offline from your own local game installation, then packed into sprite sheets by `tools/build_assets.py` |

The export is older than the game tables, so a few nodes can differ. The page says so, and the data is meant to be
refreshed after the 1.0 launch.

## Run it

The repository intentionally does **not** contain game artwork or game-derived data (see [NOTICE.md](NOTICE.md)).
To get the full page on your own machine:

1. Extract the game tables and icons from your own install into a folder, for example with
   [pathofexile-dat](https://github.com/SnosMe/poe-dat-viewer) (tables to JSON) plus a DDS to PNG conversion.
2. `pip install pillow`
3. `python tools/build_assets.py <extract-folder> .` generates `tree-data.js`, `gems-data.js` and `img/`.
4. `python -m http.server 8777` and open `http://127.0.0.1:8777/index.html`.

Without step 3 the page loads but the planner has no data.

## Roadmap

Tracked in [issues](https://github.com/noongarD/exile-dispatch/issues). Short version: refresh data after 1.0,
real builds, guides and trivia with sources, remaining wiki sections, planner polish, accessibility pass.

## Legal

This product isn't affiliated with or endorsed by Grinding Gear Games in any way. Path of Exile is a trademark of
Grinding Gear Games. See [NOTICE.md](NOTICE.md). No ads, no sales, no donations on the site.
