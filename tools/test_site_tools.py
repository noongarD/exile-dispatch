"""Unit tests for build_sitemap.py and validate_site.py (TDD coverage)."""

from __future__ import annotations

import json
import pathlib
import tempfile
import unittest

import build_sitemap
import validate_site


def create_minimal_valid_site(root: pathlib.Path) -> None:
    (root / "img" / "shorts").mkdir(parents=True, exist_ok=True)
    (root / "drafts").mkdir(parents=True, exist_ok=True)
    (root / "img" / "shorts" / "111.webp").write_bytes(b"RIFFxxxxWEBP")
    (root / "img" / "long.webp").write_bytes(b"RIFFxxxxWEBP")
    (root / "styles.css").write_text("body{margin:0}\n", encoding="utf-8")

    (root / "tree-data.js").write_text(
        "window.TREE="
        + json.dumps(
            {
                "version": "1.0.0",
                "ids": ["10", "20"],
                "nodes": [[0, 0, 5, "Start", [], "", [0], -1], [10, 0, 1, "Node", [], "", -1, -1]],
                "edges": [[0, 1]],
                "classes": [{"name": "Ranger", "str": 7, "dex": 15, "int": 7}],
                "starts": [0],
                "asc": {},
                "legacy": {"ids": ["10"], "classes": ["Ranger"]},
            }
        )
        + ";\n",
        encoding="utf-8",
    )
    (root / "node-details-data.js").write_text(
        "window.NODE_DETAILS="
        + json.dumps({"version": "1.0.0", "revision": "abc1234", "nodes": {"20": {"skill": "Test"}}})
        + ";\n",
        encoding="utf-8",
    )
    (root / "gems-data.js").write_text(
        "window.GEMS=" + json.dumps({"gems": [{"n": "Fireball", "k": "a", "t": 3, "p": "Kula ognia."}]}) + ";\n",
        encoding="utf-8",
    )
    (root / "videos-data.js").write_text(
        "window.VIDEOS="
        + json.dumps(
            {
                "schemaVersion": 1,
                "updatedAt": "2026-12-23",
                "featured": {
                    "id": "jruyo1WSV84",
                    "title": "Full Story",
                    "url": "https://www.youtube.com/watch?v=jruyo1WSV84",
                    "thumb": "img/long.webp",
                    "lang": "EN",
                },
                "shorts": [
                    {
                        "id": "111",
                        "title": "Test Short",
                        "url": "https://www.tiktok.com/@exile.dispatch/video/111",
                        "thumb": "img/shorts/111.webp",
                        "lang": "PL",
                        "category": "start",
                    }
                ],
            }
        )
        + ";\n",
        encoding="utf-8",
    )
    (root / "index.html").write_text(
        '<!doctype html><html lang="pl"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<meta name="description" content="Opis"><title>Exile Dispatch</title>'
        '<link rel="stylesheet" href="styles.css"></head>'
        '<body><a href="buildy-1-0.html">Buildy</a>'
        '<img src="img/long.webp" width="640" height="360" alt="Fabuła"></body></html>\n',
        encoding="utf-8",
    )
    (root / "buildy-1-0.html").write_text(
        '<!doctype html><html lang="pl"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<meta name="description" content="Buildy"><title>Buildy</title></head>'
        '<body><a href="./">Start</a></body></html>\n',
        encoding="utf-8",
    )
    (root / "drafts" / "hidden.html").write_text("<html></html>", encoding="utf-8")
    assert build_sitemap.main([str(root), "--date", "2026-12-23"]) == 0


class SiteToolsTests(unittest.TestCase):
    def test_valid_site_passes_strict(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            create_minimal_valid_site(root)
            report = validate_site.validate_repo(root)
            self.assertTrue(report["ok"], report["errors"])
            self.assertEqual(report["warnings"], [])
            self.assertEqual(report["stats"]["sitemapUrls"], 2)
            self.assertEqual(build_sitemap.main([str(root), "--date", "2026-12-23", "--check"]), 0)

    def test_missing_sitemap_and_robots_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            create_minimal_valid_site(root)
            (root / "sitemap.xml").unlink()
            (root / "robots.txt").unlink()
            report = validate_site.validate_repo(root)
            self.assertFalse(report["ok"])
            self.assertTrue(any("sitemap.xml" in e for e in report["errors"]))
            self.assertTrue(any("robots.txt" in e for e in report["errors"]))

    def test_broken_local_ref_and_external_script_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            create_minimal_valid_site(root)
            (root / "index.html").write_text(
                '<!doctype html><html lang="pl"><head><meta name="viewport" content="width=device-width">'
                '<title>T</title><script src="https://cdn.example.com/tracker.js"></script></head>'
                '<body><a href="nie-istnieje.html">404</a></body></html>',
                encoding="utf-8",
            )
            report = validate_site.validate_repo(root)
            self.assertFalse(report["ok"])
            self.assertTrue(any("forbidden third-party asset" in e for e in report["errors"]))
            self.assertTrue(any("broken local reference" in e for e in report["errors"]))

    def test_tree_version_mismatch_and_missing_legacy_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            create_minimal_valid_site(root)
            (root / "tree-data.js").write_text(
                'window.TREE={"version":"1.1.0","ids":["10"],"nodes":[[0,0,5,"S",[], "", [0], -1]],'
                '"classes":[{"name":"Ranger"}],"starts":[0]};',
                encoding="utf-8",
            )
            report = validate_site.validate_repo(root)
            self.assertFalse(report["ok"])
            self.assertTrue(any("legacy" in e for e in report["errors"]))
            self.assertTrue(any("Version mismatch" in e for e in report["errors"]))

    def test_incomplete_or_test_gem_entries_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            create_minimal_valid_site(root)
            gems = [{"n": "[DNT] Test", "k": "a", "t": 1, "p": "x"}, {"n": "Spark", "k": "a", "t": 0}]
            (root / "gems-data.js").write_text("window.GEMS=" + json.dumps({"gems": gems}) + ";", encoding="utf-8")
            report = validate_site.validate_repo(root)
            self.assertFalse(report["ok"])
            self.assertTrue(any("[DNT] Test" in e for e in report["errors"]))
            self.assertTrue(any("Spark" in e for e in report["errors"]))

    def test_duplicate_video_id_and_missing_thumb_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            create_minimal_valid_site(root)
            (root / "videos-data.js").write_text(
                "window.VIDEOS="
                + json.dumps(
                    {
                        "schemaVersion": 1,
                        "updatedAt": "2026-12-23",
                        "shorts": [
                            {
                                "id": "111",
                                "title": "A",
                                "url": "https://www.tiktok.com/@exile.dispatch/video/111",
                                "thumb": "img/shorts/111.webp",
                            },
                            {
                                "id": "111",
                                "title": "B",
                                "url": "https://www.tiktok.com/@exile.dispatch/video/111",
                                "thumb": "img/shorts/missing.webp",
                            },
                        ],
                    }
                )
                + ";",
                encoding="utf-8",
            )
            report = validate_site.validate_repo(root)
            self.assertFalse(report["ok"])
            self.assertTrue(any("duplicate short id" in e for e in report["errors"]))
            self.assertTrue(any("missing thumb" in e for e in report["errors"]))

    def test_stale_phrase_produces_warning(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            create_minimal_valid_site(root)
            html = (root / "index.html").read_text(encoding="utf-8").replace("Buildy", "Film: wkrótce")
            (root / "index.html").write_text(html, encoding="utf-8")
            report = validate_site.validate_repo(root)
            self.assertTrue(report["ok"])
            self.assertTrue(any("stale pre-launch phrase" in w for w in report["warnings"]))


if __name__ == "__main__":
    unittest.main()
