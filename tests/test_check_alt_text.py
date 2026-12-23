"""Tests for scripts/check_alt_text.py.

Run from the repository root with: python -m unittest discover -s tests
"""

import contextlib
import io
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_alt_text as cat  # noqa: E402

GOOD = """<img src="assets/chart.png" alt="Bars of three medians">
![Two swatches](assets/themes.png)
"""


def run(readme, kit=None):
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        (root / "README.md").write_text(readme, encoding="utf-8")
        args = ["--check", "--root", folder]
        if kit is not None:
            (root / "posts.md").write_text(kit, encoding="utf-8")
            args += ["--kit", str(root / "posts.md")]
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cat.main(args)
        return code, out.getvalue()


class ReadmeTests(unittest.TestCase):
    def test_the_real_readme_passes(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cat.main(["--check"]), 0)

    def test_images_with_alt_text_pass(self):
        self.assertEqual(run(GOOD)[0], 0)

    def test_each_planted_image_fails(self):
        for planted in ('<img src="assets/x.png">',
                        '<img src="assets/x.png" alt="">',
                        '<img src="assets/x.png" alt="   ">',
                        '<img src="assets/x.png" alt="x.png">',
                        '<img src="assets/x.png" alt="X">',
                        '<img\n  src="assets/x.png"\n  alt="x.png">',
                        "![](assets/x.png)",
                        "![x.png](assets/x.png)",
                        "![**x.png**](assets/x.png)",
                        "![x\\.png](assets/x.png)",
                        "![][shot]\n\n[shot]: assets/x.png",
                        "![x.png][shot]\n\n[shot]: assets/x.png"):
            with self.subTest(planted=planted):
                code, out = run(GOOD + planted + "\n")
                self.assertEqual(code, 1)
                self.assertIn("assets/x.png", out)

    def test_code_is_not_read_as_an_image(self):
        self.assertEqual(run(GOOD + "```\n![](a.png)\n```\nAn `<img src=b.png>` tag.\n")[0], 0)

    def test_a_readme_with_no_image_fails(self):
        self.assertEqual(run("# Empty\n")[0], 1)


class KitTests(unittest.TestCase):
    def test_a_post_with_alt_text_passes(self):
        self.assertEqual(run(GOOD, "## 1. A\n\nImage: `images/a.png`.\n\nAlt text: Three bars\n")[0], 0)

    def test_each_planted_post_fails(self):
        good = "## 2. B\n\nImage: `images/b.png`.\n\nAlt text: Two lines\n"
        for planted in ("Image: `images/a.png`.\n",
                        "Image: `images/a.png`.\n\nAlt text:\n",
                        "Image: `images/a.png`.\n\nAlt text: a.png\n",
                        "Image: `images/a.png`.\n\nAlt text: `a.png`.\n",
                        "- Image: `images/a.png`\n",
                        "  Image: `images/a.png`\n",
                        "**Image:** `images/a.png`\n",
                        "Image: images/a.png\n",
                        "Images: `images/a.png`, `images/c.png`\n"):
            with self.subTest(planted=planted):
                code, out = run(GOOD, "## 1. A\n\n" + planted + good)
                self.assertEqual(code, 1)
                self.assertIn("images/a.png", out)
                self.assertNotIn("images/b.png", out)

    def test_a_post_waiting_on_an_image_is_skipped(self):
        kit = "## 1. A\n\nImage: waiting.\n\n## 2. B\n\nImage: `images/b.png`.\nAlt text: Two lines\n"
        self.assertEqual(run(GOOD, kit)[0], 0)


if __name__ == "__main__":
    unittest.main()
