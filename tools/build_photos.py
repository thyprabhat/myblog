#!/usr/bin/env python3
"""
Build the photo gallery from the JPEGs in photos/originals/.

For every photo it:
  * turns it the right way up (the a6300 stores portrait shots sideways),
  * makes a web-size copy (photos/large/, 2400 px) and a thumbnail (photos/thumb/, 900 px),
  * removes ALL metadata from those copies, including GPS location,
  * reads the camera settings (lens, focal length, aperture, shutter, ISO, date),
  * writes everything the website needs to assets/photos.js.

Titles, categories and locations live in photos/captions.json. New photos are
added there automatically with a placeholder title, so you only fill in the words.

Usage (from the site/ folder):
    pip install Pillow          # once
    python3 tools/build_photos.py
    python3 tools/build_photos.py --force   # rebuild every image, not just new ones
"""
import json
import sys
from fractions import Fraction
from pathlib import Path

try:
    from PIL import Image, ImageOps
except ImportError:
    sys.exit("Pillow is not installed. Run:  pip install Pillow")

SITE = Path(__file__).resolve().parent.parent
ORIGINALS = SITE / "photos" / "originals"
LARGE = SITE / "photos" / "large"
THUMB = SITE / "photos" / "thumb"
CAPTIONS = SITE / "photos" / "captions.json"
OUTPUT = SITE / "assets" / "photos.js"

LARGE_EDGE, THUMB_EDGE = 2400, 900
CROP_FACTOR = 1.5  # APS-C, used only if the file has no 35mm-equivalent tag

# EXIF tag numbers
EXIF_IFD = 0x8769
MAKE, MODEL = 0x010F, 0x0110
LENS_MODEL, FOCAL, FOCAL_35 = 0xA434, 0x920A, 0xA405
FNUMBER, EXPOSURE, ISO, TAKEN = 0x829D, 0x829A, 0x8827, 0x9003

CAMERA_NAMES = {"ILCE-6300": "Sony α6300"}


def nice_shutter(value):
    if not value:
        return None
    v = float(value)
    if v >= 1:
        return f'{v:g}"'
    return f"1/{round(1 / v)}"


def read_settings(img):
    exif = img.getexif()
    sub = exif.get_ifd(EXIF_IFD)
    model = str(exif.get(MODEL, "")).strip()
    lens = str(sub.get(LENS_MODEL, "")).strip()
    if lens in ("", "----"):  # some adapted / manual lenses report nothing useful
        lens = None
    focal = float(sub[FOCAL]) if sub.get(FOCAL) else None
    focal35 = sub.get(FOCAL_35) or (round(focal * CROP_FACTOR) if focal else None)
    fnum = float(sub[FNUMBER]) if sub.get(FNUMBER) else None
    taken = str(sub.get(TAKEN, "")).strip()
    return {
        "camera": CAMERA_NAMES.get(model, model or None),
        "lens": lens,
        "focal": f"{focal:g}mm" if focal else None,
        "focal35": f"{int(focal35)}mm" if focal35 else None,
        "aperture": f"ƒ/{fnum:g}" if fnum else None,
        "shutter": nice_shutter(sub.get(EXPOSURE)),
        "iso": int(sub[ISO]) if sub.get(ISO) else None,
        # "2026:07:09 08:12:09" -> "2026-07-09"
        "date": taken[:10].replace(":", "-") if len(taken) >= 10 else None,
    }


def save_resized(img, path, edge, quality):
    copy = img.copy()
    copy.thumbnail((edge, edge), Image.LANCZOS)
    # Saving without exif= drops all metadata (GPS, serial numbers, etc.).
    copy.convert("RGB").save(path, "JPEG", quality=quality, optimize=True, progressive=True)
    return copy.size


def main():
    force = "--force" in sys.argv
    for d in (LARGE, THUMB):
        d.mkdir(parents=True, exist_ok=True)

    captions = json.loads(CAPTIONS.read_text("utf-8")) if CAPTIONS.exists() else {}
    files = sorted(p for p in ORIGINALS.iterdir() if p.suffix.lower() in (".jpg", ".jpeg"))
    if not files:
        sys.exit(f"No JPEGs found in {ORIGINALS}. Copy your photos there first.")

    photos = []
    for src in files:
        stem = src.stem.lower()
        large, thumb = LARGE / f"{stem}.jpg", THUMB / f"{stem}.jpg"
        with Image.open(src) as raw:
            settings = read_settings(raw)
            img = ImageOps.exif_transpose(raw)  # rotate portrait shots upright
            if force or not large.exists() or large.stat().st_mtime < src.stat().st_mtime:
                w, h = save_resized(img, large, LARGE_EDGE, 84)
                save_resized(img, thumb, THUMB_EDGE, 80)
                print(f"  built   {src.name}")
            else:
                with Image.open(large) as done:
                    w, h = done.size
                print(f"  ok      {src.name}")

        info = captions.setdefault(src.name, {
            "title": src.stem, "category": "Uncategorised", "location": "", "featured": False, "art": "",
        })
        photos.append({
            "id": stem,
            "title": info.get("title") or src.stem,
            "category": info.get("category") or "Uncategorised",
            "location": info.get("location") or "",
            "featured": bool(info.get("featured")),
            # the illustration shown on the card before it flips (art/photos/<name>.svg)
            "art": f"art/photos/{info['art']}.svg" if info.get("art") and (SITE / "art" / "photos" / f"{info['art']}.svg").exists() else None,
            "_order": list(captions).index(src.name),
            "large": f"photos/large/{stem}.jpg",
            "thumb": f"photos/thumb/{stem}.jpg",
            "w": w, "h": h,
            **settings,
        })

    photos.sort(key=lambda p: (p["date"] or "", -p["_order"]), reverse=True)
    for p in photos:
        del p["_order"]
    CAPTIONS.write_text(json.dumps(captions, indent=2, ensure_ascii=False) + "\n", "utf-8")
    OUTPUT.write_text(
        "// Generated by tools/build_photos.py. Edit photos/captions.json instead.\n"
        "window.PHOTOS = " + json.dumps(photos, indent=1, ensure_ascii=False) + ";\n",
        "utf-8",
    )
    # Same data for the site builder, so posts can embed a photo with its settings: {photo DSC02415}
    (SITE / "photos" / "photos.json").write_text(json.dumps(photos, indent=1, ensure_ascii=False) + "\n", "utf-8")
    print(f"\n{len(photos)} photos -> {OUTPUT.relative_to(SITE)} and photos/photos.json")
    untitled = [n for n, c in captions.items() if c.get("title") == Path(n).stem]
    if untitled:
        print(f"Tip: {len(untitled)} photo(s) still need a title in photos/captions.json")


if __name__ == "__main__":
    main()
