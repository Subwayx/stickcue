import tempfile
import unittest
from pathlib import Path

from PIL import Image
from stickcue import parse, render


class CueTests(unittest.TestCase):
    def test_comments_and_spaces(self):
        self.assertEqual(parse("# notes\n\n1.5 wave Hi there"), [(1.5, "wave", "Hi there")])

    def test_invalid_cues(self):
        for text in ("", "nan idle Hi", "0 walk Hi", "1 spin Hi", "1 jump",
                     "1 wave " + "x"*37, "20 idle A\n20 jump B"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse(text)

    def test_export(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "out.gif"
            render("\n".join(f"0.4 {a} Test" for a in ("idle", "walk", "jump", "wave")), path)
            with Image.open(path) as gif:
                self.assertEqual(gif.size, (640, 360))
                self.assertEqual(gif.n_frames, 20)
                self.assertEqual(gif.info["loop"], 0)
                for i in range(gif.n_frames):
                    gif.seek(i)
                    gif.load()
                    self.assertEqual(gif.info["duration"], 80)


if __name__ == "__main__":
    unittest.main()
