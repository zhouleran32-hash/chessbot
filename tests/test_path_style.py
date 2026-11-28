"""First board loads a local face and does not call a font CDN."""

import unittest

from core.path_style import path_css


class PathStyleTests(unittest.TestCase):
    def test_css_embeds_comic_neue_without_a_cdn(self):
        css = path_css()
        self.assertIn("Comic Neue", css)
        self.assertIn(".st-key-first_board", css)
        self.assertNotIn(".stApp", css)
        self.assertNotIn("fonts.googleapis.com", css)
        self.assertNotIn("cdn.jsdelivr.net", css)
        self.assertGreater(len(css), 20000)
