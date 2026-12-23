"""Generate and verify sitemap.xml and robots.txt for Exile Dispatch (GitHub Pages).

Usage:
  python tools/build_sitemap.py [repo_root] [--base-url URL] [--date YYYY-MM-DD]
  python tools/build_sitemap.py [repo_root] --check

Uses only the Python standard library. Output files use UTF-8 without BOM and LF line endings.
"""

from __future__ import annotations

import argparse
import datetime as dt
import pathlib
import subprocess
import sys
import xml.etree.ElementTree as ET

DEFAULT_BASE_URL = "https://noongard.github.io/exile-dispatch/"
EXCLUDED_HTML = {"404.html"}
# Pages with query-driven dynamic content (e.g. wezel.html?id=...) are excluded unless indexable standalone
QUERY_ONLY_HTML = {"wezel.html"}


def git_lastmod(repo_root: pathlib.Path, rel_path: str, fallback: str) -> str:
    """Return YYYY-MM-DD of the last git commit touching rel_path, or fallback."""
    try:
        res = subprocess.run(
            ["git", "-C", str(repo_root), "log", "-1", "--format=%cs", "--", rel_path],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        date_str = res.stdout.strip()
        if res.returncode == 0 and len(date_str) == 10:
            return date_str
    except (OSError, subprocess.SubprocessError):
        pass
    return fallback


def discover_pages(repo_root: pathlib.Path) -> list[pathlib.Path]:
    """Return sorted top-level public HTML pages."""
    pages: list[pathlib.Path] = []
    for path in sorted(repo_root.glob("*.html"), key=lambda p: p.name):
        # google<token>.html is a Search Console ownership file, not a page.
        if path.name in EXCLUDED_HTML or path.name in QUERY_ONLY_HTML or path.match("google*.html"):
            continue
        pages.append(path)
    # Keep index.html first for readability
    pages.sort(key=lambda p: (0 if p.name == "index.html" else 1, p.name))
    return pages


def render_sitemap(repo_root: pathlib.Path, base_url: str, fallback_date: str) -> str:
    base = base_url.rstrip("/") + "/"
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for page in discover_pages(repo_root):
        loc = base if page.name == "index.html" else f"{base}{page.name}"
        lastmod = git_lastmod(repo_root, page.name, fallback_date)
        lines.append("  <url>")
        lines.append(f"    <loc>{loc}</loc>")
        lines.append(f"    <lastmod>{lastmod}</lastmod>")
        lines.append("  </url>")
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def render_robots(base_url: str) -> str:
    base = base_url.rstrip("/") + "/"
    return (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /drafts/\n"
        "Disallow: /tools/\n"
        "\n"
        f"Sitemap: {base}sitemap.xml\n"
    )


def validate_xml(xml_text: str) -> None:
    ET.fromstring(xml_text)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build or check sitemap.xml and robots.txt.")
    parser.add_argument("repo_root", nargs="?", default=".", help="Path to repository root")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL, help="Public site base URL")
    parser.add_argument(
        "--date",
        default=dt.date.today().isoformat(),
        help="Fallback YYYY-MM-DD date when git history is unavailable",
    )
    parser.add_argument(
        "--out-dir",
        default=None,
        help="Optional output directory (defaults to repo_root)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify existing sitemap.xml and robots.txt match generated output without writing",
    )
    args = parser.parse_args(argv)

    repo_root = pathlib.Path(args.repo_root).resolve()
    out_dir = pathlib.Path(args.out_dir).resolve() if args.out_dir else repo_root

    sitemap_xml = render_sitemap(repo_root, args.base_url, args.date)
    validate_xml(sitemap_xml)
    robots_txt = render_robots(args.base_url)

    sitemap_path = out_dir / "sitemap.xml"
    robots_path = out_dir / "robots.txt"

    if args.check:
        mismatches: list[str] = []
        if not sitemap_path.exists() or sitemap_path.read_text(encoding="utf-8") != sitemap_xml:
            mismatches.append("sitemap.xml")
        if not robots_path.exists() or robots_path.read_text(encoding="utf-8") != robots_txt:
            mismatches.append("robots.txt")
        if mismatches:
            print("OUT OF DATE:", ", ".join(mismatches))
            return 1
        print("OK: sitemap.xml and robots.txt are up to date.")
        return 0

    out_dir.mkdir(parents=True, exist_ok=True)
    sitemap_path.write_text(sitemap_xml, encoding="utf-8", newline="\n")
    robots_path.write_text(robots_txt, encoding="utf-8", newline="\n")
    print(f"Wrote {sitemap_path} and {robots_path} ({len(discover_pages(repo_root))} URLs).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
