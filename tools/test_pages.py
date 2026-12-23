"""Checks every public page has the shared footer, tab icon and share image."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class PageFrameTest(unittest.TestCase):
    def test_every_page_has_footer_icon_and_share_image(self):
        pages = sorted(ROOT.glob("*.html"))
        self.assertGreater(len(pages), 1)
        for page in pages:
            text = page.read_text(encoding="utf-8")
            for needle in ('rel="icon" href="img/favicon.svg"', 'property="og:image"',
                           'class="site-foot"', "nieoficjalny projekt fanowski",
                           'href="zasady.html"'):
                with self.subTest(page=page.name, needle=needle):
                    self.assertIn(needle, text)


if __name__ == "__main__":
    unittest.main()
