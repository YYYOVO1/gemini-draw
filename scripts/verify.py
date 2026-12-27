"""Offline validation for a single Gemini export and its optional preview."""
import argparse
import hashlib
import json
from pathlib import Path
import warnings
from PIL import Image, ImageChops, ImageStat


def inspect(path):
    with warnings.catch_warnings():
        warnings.simplefilter("error", Image.DecompressionBombWarning)
        with Image.open(path, formats=("PNG", "JPEG", "WEBP")) as im:
            im.verify()
        with Image.open(path, formats=("PNG", "JPEG", "WEBP")) as im:
            if getattr(im, "n_frames", 1) != 1:
                raise ValueError("Expected a single still image")
            im.load()
            meta = dict(format=im.format, width=im.width, height=im.height)
            thumb = im.convert("RGB").resize((128, 128), Image.Resampling.LANCZOS)
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    meta["sha256"] = digest.hexdigest()
    return meta, thumb


def compare(candidate, preview=None, source="preview"):
    result, thumb = inspect(candidate)
    result.update(source=source, original_verified=False)
    if preview:
        ref, small = inspect(preview)
        w, h = result["width"], result["height"]
        x, y = ref["width"], ref["height"]
        result["preview_size"] = [x, y]
        result["same_dimensions"] = (w, h) == (x, y)
        result["larger_both_axes"] = w > x and h > y
        result["aspect_ratio_delta"] = round(abs(w * y / (h * x) - 1), 5)
        diff = ImageChops.difference(thumb, small)
        result["mean_rgb_difference_0_255"] = round(sum(ImageStat.Stat(diff).mean) / 3, 3)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--preview", type=Path)
    parser.add_argument("--source", choices=["download", "copy", "preview"], required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(compare(args.candidate, args.preview, args.source), indent=2))
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError,
            Image.DecompressionBombWarning) as error:
        parser.error(str(error))
