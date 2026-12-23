"""Static integrity, privacy and frontend-backend data contract validator for Exile Dispatch.

Usage:
  python tools/validate_site.py [repo_root] [--strict] [--json]

Exit codes:
  0 = all required checks passed
  1 = one or more errors found (or warnings when --strict is set)

Uses only the Python standard library. No network requests are made.
"""

from __future__ import annotations

import argparse
import html.parser
import json
import pathlib
import re
import sys
import urllib.parse
import xml.etree.ElementTree as ET
from typing import Any

STALE_PHRASES = (
    "film: wkrótce",
    "sprawdzimy go po premierze",
    "sprawdzamy ją w grze po premierze",
    "weryfikacja porad w grze po premierze",
    "kolejność ustalimy po premierze",
)

FORBIDDEN_EXTERNAL_TAGS = {
    "script": "src",
    "iframe": "src",
    "img": "src",
    "source": "src",
}


class PageAuditParser(html.parser.HTMLParser):
    """Collect links, assets, metadata and basic accessibility markers from one HTML file."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.html_lang: str | None = None
        self.has_title = False
        self.has_viewport = False
        self.has_description = False
        self.in_title = False
        self.title_text: list[str] = []
        self.local_refs: list[tuple[str, str]] = []
        self.external_asset_violations: list[tuple[str, str]] = []
        self.imgs_missing_alt: list[str] = []
        self.imgs_missing_dims: list[str] = []
        self.text_chunks: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        t = tag.lower()

        if t == "html":
            self.html_lang = attr_map.get("lang") or None
        elif t == "title":
            self.in_title = True
        elif t == "meta":
            name = attr_map.get("name", "").lower()
            if name == "viewport" and attr_map.get("content"):
                self.has_viewport = True
            elif name == "description" and attr_map.get("content"):
                self.has_description = True
        elif t == "iframe":
            self.external_asset_violations.append(("iframe", attr_map.get("src", "<inline>")))

        if t == "img":
            src = attr_map.get("src", "")
            if "alt" not in attr_map:
                self.imgs_missing_alt.append(src or "<missing src>")
            if not (attr_map.get("width") and attr_map.get("height")):
                self.imgs_missing_dims.append(src or "<missing src>")

        # Check forbidden external assets (zero third-party runtime requests policy)
        if t in FORBIDDEN_EXTERNAL_TAGS:
            ref_attr = FORBIDDEN_EXTERNAL_TAGS[t]
            val = attr_map.get(ref_attr, "").strip()
            if val.startswith(("http://", "https://", "//")):
                self.external_asset_violations.append((t, val))

        if t == "link":
            rel = attr_map.get("rel", "").lower().split()
            href = attr_map.get("href", "").strip()
            if any(r in ("stylesheet", "preload", "modulepreload", "icon") for r in rel):
                if href.startswith(("http://", "https://", "//")):
                    self.external_asset_violations.append(("link:" + ",".join(rel), href))

        # Collect local asset / navigation references
        for ref_attr in ("href", "src"):
            if ref_attr in attr_map:
                val = attr_map[ref_attr].strip()
                if not val or val.startswith(("#", "http://", "https://", "//", "mailto:", "tel:", "data:", "javascript:")):
                    continue
                self.local_refs.append((f"{t}[{ref_attr}]", val))

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title":
            self.in_title = False
            if "".join(self.title_text).strip():
                self.has_title = True

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_text.append(data)
        self.text_chunks.append(data)


def parse_window_js(path: pathlib.Path, var_name: str) -> dict[str, Any]:
    """Parse a `window.<VAR>=<json>;` data bundle into a Python object."""
    raw = path.read_text(encoding="utf-8").strip()
    prefix = f"window.{var_name}="
    if not raw.startswith(prefix):
        # Allow optional spaces around '='
        m = re.match(rf"^window\.{re.escape(var_name)}\s*=\s*", raw)
        if not m:
            raise ValueError(f"{path.name}: expected prefix 'window.{var_name}='")
        payload = raw[m.end():]
    else:
        payload = raw[len(prefix):]
    if payload.endswith(";"):
        payload = payload[:-1]
    data = json.loads(payload)
    if not isinstance(data, dict):
        raise ValueError(f"{path.name}: top-level JSON must be an object")
    return data


def resolve_local_ref(repo_root: pathlib.Path, html_path: pathlib.Path, ref: str) -> pathlib.Path | None:
    """Resolve a local href/src safely inside repo_root. Returns None if it escapes repo_root."""
    parsed = urllib.parse.urlsplit(ref)
    rel_part = urllib.parse.unquote(parsed.path)
    if not rel_part or rel_part in (".", "./"):
        return repo_root / "index.html"
    if rel_part.startswith("/"):
        candidate = (repo_root / rel_part.lstrip("/")).resolve()
    else:
        candidate = (html_path.parent / rel_part).resolve()
    try:
        candidate.relative_to(repo_root)
    except ValueError:
        return None
    if candidate.is_dir():
        return candidate / "index.html"
    return candidate


def check_videos_bundle(
    repo_root: pathlib.Path,
    videos_path: pathlib.Path,
    errors: list[str],
    warnings: list[str],
) -> None:
    try:
        data = parse_window_js(videos_path, "VIDEOS")
    except Exception as exc:
        errors.append(f"videos-data.js parse error: {exc}")
        return

    for req_key in ("schemaVersion", "updatedAt", "shorts"):
        if req_key not in data:
            errors.append(f"videos-data.js missing required key '{req_key}'")

    shorts = data.get("shorts")
    if not isinstance(shorts, list) or not shorts:
        errors.append("videos-data.js: 'shorts' must be a non-empty list")
        return

    seen_ids: set[str] = set()
    for idx, item in enumerate(shorts):
        if not isinstance(item, dict):
            errors.append(f"videos-data.js shorts[{idx}]: entry must be an object")
            continue
        vid = str(item.get("id", "")).strip()
        title = str(item.get("title", "")).strip()
        url = str(item.get("url", "")).strip()
        thumb = str(item.get("thumb", "")).strip()
        if not vid or not title:
            errors.append(f"videos-data.js shorts[{idx}]: missing id or title")
        elif vid in seen_ids:
            errors.append(f"videos-data.js: duplicate short id '{vid}'")
        seen_ids.add(vid)

        if not url.startswith("https://"):
            errors.append(f"videos-data.js shorts[{idx}] ({vid}): url must start with https://")
        if thumb:
            thumb_path = resolve_local_ref(repo_root, videos_path, thumb)
            if thumb_path is None or not thumb_path.exists():
                errors.append(f"videos-data.js shorts[{idx}] ({vid}): missing thumb '{thumb}'")
        else:
            warnings.append(f"videos-data.js shorts[{idx}] ({vid}): empty thumb")

    featured = data.get("featured")
    if featured is not None:
        if not isinstance(featured, dict):
            errors.append("videos-data.js: 'featured' must be an object when present")
        else:
            f_url = str(featured.get("url", "")).strip()
            f_thumb = str(featured.get("thumb", "")).strip()
            if not f_url.startswith("https://"):
                errors.append("videos-data.js featured: url must start with https://")
            if f_thumb:
                f_thumb_path = resolve_local_ref(repo_root, videos_path, f_thumb)
                if f_thumb_path is None or not f_thumb_path.exists():
                    errors.append(f"videos-data.js featured: missing thumb '{f_thumb}'")


def validate_repo(repo_root: pathlib.Path) -> dict[str, Any]:
    repo_root = repo_root.resolve()
    errors: list[str] = []
    warnings: list[str] = []
    stats: dict[str, Any] = {}

    # 1. SEO / crawl files
    sitemap_path = repo_root / "sitemap.xml"
    robots_path = repo_root / "robots.txt"
    if not sitemap_path.exists():
        errors.append("Missing sitemap.xml")
    else:
        try:
            tree = ET.fromstring(sitemap_path.read_text(encoding="utf-8"))
            locs = [el.text or "" for el in tree.iter() if el.tag.endswith("loc")]
            stats["sitemapUrls"] = len(locs)
            if not locs:
                errors.append("sitemap.xml contains 0 <loc> entries")
        except Exception as exc:
            errors.append(f"Invalid sitemap.xml: {exc}")

    if not robots_path.exists():
        errors.append("Missing robots.txt")
    else:
        robots_text = robots_path.read_text(encoding="utf-8")
        if "Sitemap:" not in robots_text:
            warnings.append("robots.txt does not declare a Sitemap: directive")

    # 2. Game & planner data consistency
    tree_path = repo_root / "tree-data.js"
    details_path = repo_root / "node-details-data.js"
    gems_path = repo_root / "gems-data.js"

    tree_data: dict[str, Any] | None = None
    if not tree_path.exists():
        errors.append("Missing tree-data.js")
    else:
        try:
            tree_data = parse_window_js(tree_path, "TREE")
            ids = tree_data.get("ids") or []
            nodes = tree_data.get("nodes") or []
            classes = tree_data.get("classes") or []
            starts = tree_data.get("starts") or []
            legacy = tree_data.get("legacy") or {}
            stats["treeVersion"] = tree_data.get("version")
            stats["treeNodes"] = len(ids)
            if len(ids) != len(nodes) or len(ids) == 0:
                errors.append(f"tree-data.js mismatch: {len(ids)} ids vs {len(nodes)} nodes")
            if len(classes) == 0 or len(starts) == 0:
                errors.append("tree-data.js missing classes or starts")
            if not isinstance(legacy, dict) or not legacy.get("ids") or not legacy.get("classes"):
                errors.append("tree-data.js missing 'legacy' 0.5.5 compatibility map for old #n= links")
        except Exception as exc:
            errors.append(f"tree-data.js parse error: {exc}")

    if not details_path.exists():
        errors.append("Missing node-details-data.js")
    else:
        try:
            details_data = parse_window_js(details_path, "NODE_DETAILS")
            d_nodes = details_data.get("nodes") or {}
            stats["nodeDetailsCount"] = len(d_nodes)
            if tree_data is not None:
                if details_data.get("version") != tree_data.get("version"):
                    errors.append(
                        f"Version mismatch: tree-data.js={tree_data.get('version')} "
                        f"vs node-details-data.js={details_data.get('version')}"
                    )
                id_set = set(tree_data.get("ids") or [])
                orphans = [nid for nid in d_nodes if nid not in id_set]
                if orphans:
                    errors.append(
                        f"node-details-data.js has {len(orphans)} IDs missing from tree-data.js "
                        f"(sample: {orphans[:5]})"
                    )
        except Exception as exc:
            errors.append(f"node-details-data.js parse error: {exc}")

    if not gems_path.exists():
        errors.append("Missing gems-data.js")
    else:
        try:
            gems_data = parse_window_js(gems_path, "GEMS")
            gems = gems_data.get("gems")
            if not isinstance(gems, list) or len(gems) == 0:
                errors.append("gems-data.js: 'gems' must be a non-empty list")
            else:
                stats["gemsCount"] = len(gems)
                for gem in gems:
                    name = str(gem.get("n", ""))
                    if "DNT" in name:
                        errors.append(f"gems-data.js: test entry '{name}'")
                    elif not (name and gem.get("k") in ("a", "s") and gem.get("t") and gem.get("p")):
                        errors.append(f"gems-data.js: incomplete gem entry '{name}'")
        except Exception as exc:
            errors.append(f"gems-data.js parse error: {exc}")

    videos_path = repo_root / "videos-data.js"
    if videos_path.exists():
        check_videos_bundle(repo_root, videos_path, errors, warnings)
        stats["hasVideosBundle"] = True
    else:
        stats["hasVideosBundle"] = False

    # 3. HTML audit across top-level public pages
    # google<token>.html is a Search Console ownership file, not a page.
    html_files = sorted(
        (p for p in repo_root.glob("*.html") if not p.match("google*.html")), key=lambda p: p.name
    )
    stats["htmlPages"] = len(html_files)
    if not html_files:
        errors.append("No top-level HTML files found")

    for html_path in html_files:
        raw = html_path.read_text(encoding="utf-8")
        parser = PageAuditParser()
        parser.feed(raw)

        if not parser.html_lang:
            warnings.append(f"{html_path.name}: missing lang attribute on <html>")
        if not parser.has_title:
            errors.append(f"{html_path.name}: missing or empty <title>")
        if not parser.has_viewport:
            errors.append(f"{html_path.name}: missing <meta name='viewport'>")
        if not parser.has_description:
            warnings.append(f"{html_path.name}: missing <meta name='description'>")

        for tag_label, ext_url in parser.external_asset_violations:
            errors.append(f"{html_path.name}: forbidden third-party asset {tag_label} -> {ext_url}")

        for ref_label, ref_val in parser.local_refs:
            resolved = resolve_local_ref(repo_root, html_path, ref_val)
            if resolved is None:
                errors.append(f"{html_path.name}: local path escapes repository {ref_label} -> {ref_val}")
            elif not resolved.exists():
                errors.append(f"{html_path.name}: broken local reference {ref_label} -> {ref_val}")

        if parser.imgs_missing_alt:
            warnings.append(
                f"{html_path.name}: {len(parser.imgs_missing_alt)} <img> missing alt "
                f"(sample: {parser.imgs_missing_alt[:3]})"
            )
        if parser.imgs_missing_dims:
            warnings.append(
                f"{html_path.name}: {len(parser.imgs_missing_dims)} <img> missing width/height (CLS risk, "
                f"sample: {parser.imgs_missing_dims[:3]})"
            )

        lower_text = "".join(parser.text_chunks).lower()
        for phrase in STALE_PHRASES:
            if phrase in lower_text:
                warnings.append(f"{html_path.name}: stale pre-launch phrase found: '{phrase}'")

        # Check inline SH array thumbs if present (legacy inline list before videos-data.js migration)
        sh_block = re.search(r"const\s+SH\s*=\s*\[(.*?)\];", raw, re.S)
        if sh_block:
            inline_ids = re.findall(r"\['(\d+)'", sh_block.group(1))
            seen_inline: set[str] = set()
            for sid in inline_ids:
                if sid in seen_inline:
                    errors.append(f"{html_path.name}: duplicate inline short id '{sid}'")
                seen_inline.add(sid)
                thumb_file = repo_root / "img" / "shorts" / f"{sid}.webp"
                if not thumb_file.exists():
                    errors.append(f"{html_path.name}: missing thumbnail img/shorts/{sid}.webp")

    return {
        "ok": len(errors) == 0,
        "repo": str(repo_root),
        "stats": stats,
        "errors": errors,
        "warnings": warnings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Exile Dispatch static site integrity.")
    parser.add_argument("repo_root", nargs="?", default=".", help="Path to repository root")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as failures")
    parser.add_argument("--json", dest="as_json", action="store_true", help="Output JSON report")
    args = parser.parse_args(argv)

    report = validate_repo(pathlib.Path(args.repo_root))
    failed = (not report["ok"]) or (args.strict and len(report["warnings"]) > 0)

    if args.as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        status = "FAIL" if failed else "PASS"
        print(
            f"[{status}] {report['repo']} | pages={report['stats'].get('htmlPages', 0)} "
            f"| errors={len(report['errors'])} | warnings={len(report['warnings'])}"
        )
        for err in report["errors"]:
            print(f"  ERROR: {err}")
        for warn in report["warnings"]:
            print(f"  WARN:  {warn}")

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
