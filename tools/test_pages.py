"""Checks the shared page frame, canonical addresses and the not-found page."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://noongard.github.io/exile-dispatch/"
# google<token>.html is a Search Console ownership file, not a page.
PAGES = sorted(p for p in ROOT.glob("*.html") if not p.match("google*.html"))


class PageFrameTest(unittest.TestCase):
    def test_every_page_has_footer_icon_and_share_image(self):
        self.assertGreater(len(PAGES), 1)
        for page in PAGES:
            text = page.read_text(encoding="utf-8")
            for needle in ('rel="icon" href="img/favicon.svg"', 'property="og:image"',
                           'class="site-foot"', "nieoficjalny projekt fanowski",
                           'href="zasady.html"'):
                with self.subTest(page=page.name, needle=needle):
                    self.assertIn(needle, text)

    def test_every_sitemap_page_names_its_own_address(self):
        sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
        for page in PAGES:
            # wezel.html shows thousands of nodes, so wiki-node.js sets its address.
            if page.name in ("404.html", "wezel.html"):
                continue
            url = BASE if page.name == "index.html" else BASE + page.name
            text = page.read_text(encoding="utf-8")
            with self.subTest(page=page.name):
                self.assertEqual(text.count('rel="canonical"'), 1)
                self.assertIn(f'<link rel="canonical" href="{url}">', text)
                self.assertIn(f"<loc>{url}</loc>", sitemap)

    def test_google_ownership_file_is_exact_and_not_in_sitemap(self):
        files = list(ROOT.glob("google*.html"))
        self.assertEqual(len(files), 1)
        name = files[0].name
        self.assertEqual(files[0].read_text(encoding="utf-8").strip(), f"google-site-verification: {name}")
        self.assertNotIn(name, (ROOT / "sitemap.xml").read_text(encoding="utf-8"))

    def test_not_found_page_works_at_any_depth_and_stays_out_of_search(self):
        text = (ROOT / "404.html").read_text(encoding="utf-8")
        self.assertIn(f'<base href="{BASE}">', text)
        self.assertIn('<meta name="robots" content="noindex">', text)
        self.assertNotIn('rel="canonical"', text)
        self.assertLess(text.index("<base "), text.index("<link "))
        # validate_site.py skips refs behind an absolute <base>, so check them here.
        home = (ROOT / "index.html").read_text(encoding="utf-8")
        for ref in re.findall(r'(?:href|src)="([^"]+)"', text):
            if ref.startswith("https://"):
                continue
            path, _, anchor = ref.partition("#")
            path = path.split("?")[0]
            with self.subTest(ref=ref):
                self.assertTrue((ROOT / ("index.html" if path == "./" else path)).is_file())
                if path == "./" and anchor:
                    self.assertIn(f'id="{anchor}"', home)


if __name__ == "__main__":
    unittest.main()
