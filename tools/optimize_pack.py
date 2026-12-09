#!/usr/bin/env python3
"""Shrink the pack in place before the release zip (2026-12-09, OBT log review: the 52.6 MB pack took players a median 12 s,
90th percentile 49 s, to apply after download; 13 first-timers left mid-load). Lossless only, and checked:

  * PNG: an image with at most 256 distinct RGBA colours is re-saved as an exact palette PNG (with per-entry alpha);
    any other image is re-saved with zlib level 9 + optimize. A new file is kept only if it is smaller AND it decodes
    to exactly the same RGBA pixels and size as the original. Animation strips (.png.mcmeta) are untouched (same pixels).
  * JSON / .mcmeta: re-written without whitespace, only if it parses and the re-written text parses to the same data.
    Files that don't parse as strict JSON (Minecraft reads some leniently) are left as they are.

  python3 -I tools/optimize_pack.py pack            # rewrites files under pack/ (run on the CI checkout, not your tree)
  python3 -I tools/optimize_pack.py pack --dry-run  # sizes only

Needs Pillow. The release workflow runs it right before zipping, so the repo keeps the generators' readable output.
"""
import io, json, os, sys

from PIL import Image


def rgba(im):
    return im.convert("RGBA")


def png_candidate(path):
    raw = open(path, "rb").read()
    src = Image.open(io.BytesIO(raw))
    src.load()
    ref = rgba(src)
    cols = ref.getcolors(257)
    best = None
    if cols is not None:   # <= 256 colours: exact palette
        pal = [c for _, c in cols]
        idx = {c: i for i, c in enumerate(pal)}
        p = Image.new("P", ref.size)
        p.putdata([idx[px] for px in ref.getdata()])
        flat = []
        for c in pal:
            flat.extend(c[:3])
        p.putpalette(flat)
        alpha = bytes(c[3] for c in pal)
        b = io.BytesIO()
        if all(a == 255 for a in alpha):
            p.save(b, "PNG", optimize=True)
        else:
            p.save(b, "PNG", optimize=True, transparency=alpha)
        best = b.getvalue()
    b = io.BytesIO()
    keep_mode = src if src.mode in ("RGBA", "RGB", "L", "LA", "P") else ref
    keep_mode.save(b, "PNG", optimize=True, compress_level=9)
    if best is None or len(b.getvalue()) < len(best):
        best = b.getvalue()
    if len(best) >= len(raw):
        return None
    back = rgba(Image.open(io.BytesIO(best)))
    if back.size != ref.size or back.tobytes() != ref.tobytes():
        return None
    return best


def json_candidate(path):
    raw = open(path, "rb").read()
    try:
        data = json.loads(raw.decode("utf-8"))
    except Exception:
        return None
    out = json.dumps(data, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    if len(out) >= len(raw) or json.loads(out.decode("utf-8")) != data:
        return None
    return out


def main():
    root = sys.argv[1]
    dry = "--dry-run" in sys.argv
    stats = {"png": [0, 0, 0, 0], "json": [0, 0, 0, 0]}   # files, changed, bytes before, bytes after
    for d, _, fs in os.walk(root):
        for f in fs:
            path = os.path.join(d, f)
            kind = "png" if f.endswith(".png") else ("json" if f.endswith(".json") or f.endswith(".mcmeta") else None)
            if not kind:
                continue
            size = os.path.getsize(path)
            s = stats[kind]
            s[0] += 1
            s[2] += size
            try:
                new = png_candidate(path) if kind == "png" else json_candidate(path)
            except Exception as e:
                print(f"skip {path}: {e}", file=sys.stderr)
                new = None
            if new is None:
                s[3] += size
                continue
            s[1] += 1
            s[3] += len(new)
            if not dry:
                with open(path, "wb") as fh:
                    fh.write(new)
    for k, (n, ch, a, b) in stats.items():
        print(f"{k:5s} {n:6d} files, {ch:6d} smaller: {a / 1e6:7.2f} MB -> {b / 1e6:7.2f} MB")


if __name__ == "__main__":
    main()
