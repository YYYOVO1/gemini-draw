import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from verify import compare


class VerificationTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.ref = Path(folder.name) / "ref.png"
        self.other = self.ref.with_name("other.png")
        Image.new("RGB", (160, 90), "red").save(self.ref)

    def test_copy(self):
        r = compare(self.ref, self.ref, "copy")
        self.assertTrue(r["same_dimensions"])
        self.assertFalse(r["original_verified"])
        self.assertEqual(r["mean_rgb_difference_0_255"], 0)

    def test_larger_does_not_prove_source(self):
        Image.new("RGB", (320, 180), "red").save(self.other)
        r = compare(self.other, self.ref, "download")
        self.assertTrue(r["larger_both_axes"])
        self.assertFalse(r["original_verified"])

    def test_wrong_picture(self):
        Image.new("RGB", (160, 160), "blue").save(self.other)
        r = compare(self.other, self.ref)
        self.assertGreater(r["aspect_ratio_delta"], 0.1)
        self.assertGreater(r["mean_rgb_difference_0_255"], 100)

    def test_html(self):
        self.other.write_text("<html>login</html>")
        with self.assertRaises(OSError):
            compare(self.other)

    def test_incomplete(self):
        self.other.write_bytes(self.ref.read_bytes()[:50])
        with self.assertRaises((OSError, SyntaxError)):
            compare(self.other)
