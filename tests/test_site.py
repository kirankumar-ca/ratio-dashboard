import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from build_site import build  # noqa: E402


class Site(unittest.TestCase):
    def test_published_page_is_up_to_date(self):
        with open(os.path.join(ROOT, "docs", "index.html"), encoding="utf-8") as f:
            self.assertTrue(f.read() == build(), "Run python3 build_site.py")


if __name__ == "__main__":
    unittest.main()
