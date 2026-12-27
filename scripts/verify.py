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


def compare(candidate, preview=None, source="preview", *, confirmed_export=False):
    result, thumb = inspect(candidate)
    result.update(source=source, export_attested=confirmed_export,
                  preview_match=None, original_verified=False)
    if preview:
        ref, small = inspect(preview)
        w, h = result["width"], result["height"]
        x, y = ref["width"], ref["height"]
        result["preview_size"] = [x, y]
        result["same_dimensions"] = (w, h) == (x, y)
        result["larger_both_axes"] = w > x and h > y
        delta = abs(w * y / (h * x) - 1)
        result["aspect_ratio_delta"] = round(delta, 5)
        diff = ImageChops.difference(thumb, small)
        mean = sum(ImageStat.Stat(diff).mean) / 3
        result["mean_rgb_difference_0_255"] = round(mean, 3)
        # Catch localized substitutions that a global average can hide.
        tiles = diff.resize((8, 8), Image.Resampling.BOX)
        peak = max(high for low, high in tiles.getextrema())
        result["max_tile_channel_difference"] = peak
        result["preview_match"] = delta <= 0.01 and mean <= 8 and peak <= 32
        result["original_verified"] = (
            confirmed_export and source in ("library", "download")
            and not Path(candidate).samefile(preview)
            and w >= x and h >= y and result["preview_match"]
        )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--preview", type=Path)
    parser.add_argument("--source", choices=["library", "download", "copy", "preview"], required=True)
    parser.add_argument("--confirmed-export", action="store_true",
                        help="Attest that the matching full-size UI action produced this file")
    parser.add_argument("--require-original", action="store_true",
                        help="Exit 1 if export evidence or image checks are insufficient")
    args = parser.parse_args()
    try:
        result = compare(args.candidate, args.preview, args.source,
                         confirmed_export=args.confirmed_export)
        print(json.dumps(result, indent=2))
        if args.require_original and not result["original_verified"]:
            raise SystemExit(1)
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError,
            Image.DecompressionBombWarning) as error:
        parser.error(str(error))
