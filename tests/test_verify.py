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

    def test_official_jpeg(self):
        for size in [(160, 90), (320, 180)]:
            Image.new("RGB", size, "red").save(self.other, format="JPEG")
            r = compare(self.other, self.ref, "library", confirmed_export=True)
            self.assertEqual(r["format"], "JPEG")
            self.assertTrue(r["original_verified"])

    def test_missing_evidence(self):
        self.other.write_bytes(self.ref.read_bytes())
        for src, ref, attested in [
            ("library", self.ref, False), ("download", None, True),
            ("copy", self.ref, True), ("preview", self.ref, True),
            ("library", self.other, True)
        ]:
            with self.subTest(src=src, ref=ref):
                r = compare(self.other, ref, src, confirmed_export=attested)
                self.assertFalse(r["original_verified"])

    def test_reject_bad_export(self):
        for size, color in [((80, 45), "red"), ((200, 90), "red"), ((160, 90), "blue")]:
            Image.new("RGB", size, color).save(self.other)
            self.assertFalse(compare(self.other, self.ref, "library",
                                     confirmed_export=True)["original_verified"])

    def test_local_change(self):
        im = Image.new("RGB", (160, 90), "red")
        im.paste("blue", (0, 0, 20, 11))
        im.save(self.other)
        r = compare(self.other, self.ref, "library", confirmed_export=True)
        self.assertLess(r["mean_rgb_difference_0_255"], 8)
        self.assertFalse(r["preview_match"])

    def test_incomplete(self):
        self.other.write_bytes(self.ref.read_bytes()[:50])
        with self.assertRaises((OSError, SyntaxError)):
            compare(self.other)
