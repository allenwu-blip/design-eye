"""design-eye: one review sheet plus measured numbers for a design image.

Usage:
    python3 eye_check.py <image> [--out sheet.jpg] [--json]

Writes a review sheet: the whole image at 1280 px wide, the same image at phone
width (390 px), and the 4 most detailed 100% crops. Prints measurements that
point to common problems: empty areas, colour cast, blown highlights, crushed
shadows and content crowding the edges. The numbers are hints for a human or an
agent to look at, not a verdict.

Needs only Pillow.
"""
import argparse
import os
import colorsys
import json
import sys

from PIL import Image, ImageFilter, ImageStat


def lum_hist_stats(gray):
    """Median, 95th percentile, % of pixels >= 250 and % <= 5 of a greyscale image."""
    hist = gray.histogram()
    total = sum(hist)
    acc, median, p95 = 0, None, None
    for v, n in enumerate(hist):
        acc += n
        if median is None and acc >= total * 0.5:
            median = v
        if p95 is None and acc >= total * 0.95:
            p95 = v
    clipped = sum(hist[250:]) / total * 100
    crushed = sum(hist[:6]) / total * 100
    return median, p95, round(clipped, 2), round(crushed, 2)


def analyse(path):
    im = Image.open(path)
    im.load()
    im = im.convert("RGB")
    w, h = im.size
    gray = im.convert("L")
    edge = gray.filter(ImageFilter.FIND_EDGES)

    grid = []
    for gy in range(3):
        for gx in range(3):
            box = (gx * w // 3, gy * h // 3, (gx + 1) * w // 3, (gy + 1) * h // 3)
            r, g, b = ImageStat.Stat(im.crop(box)).mean
            hue, light, sat = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
            detail = ImageStat.Stat(edge.crop(box)).mean[0]
            grid.append({"row": gy, "col": gx, "hue": round(hue * 360),
                         "saturation": round(sat, 2), "lightness": round(light, 2),
                         "detail": round(detail, 1)})
    med = sorted(c["detail"] for c in grid)[4]
    for c in grid:
        c["empty"] = c["detail"] < med * 0.35

    r, g, b = ImageStat.Stat(im).mean
    gr, br = g / max(r, 1), b / max(r, 1)
    median, p95, clipped, crushed = lum_hist_stats(gray)

    # Content crowding the edge: the busiest part of a thin border strip vs the inner area.
    # FIND_EDGES marks the image border itself, so skip the outer 2 px.
    o = 2
    s = max(2, round(min(w, h) * 0.02))
    inner = ImageStat.Stat(edge.crop((o + s, o + s, w - o - s, h - o - s))).mean[0] or 0.01
    strips = {
        "top": edge.crop((o, o, w - o, o + s)), "bottom": edge.crop((o, h - o - s, w - o, h - o)),
        "left": edge.crop((o, o, o + s, h - o)), "right": edge.crop((w - o - s, o, w - o, h - o)),
    }
    # Text cut by the frame only fills part of a strip, so look at the busiest
    # 1/20 of each strip, not the strip average.
    def busiest(strip):
        sw, sh = strip.size
        n = 20
        if sw >= sh:
            segs = [strip.crop((i * sw // n, 0, (i + 1) * sw // n, sh)) for i in range(n)]
        else:
            segs = [strip.crop((0, i * sh // n, sw, (i + 1) * sh // n)) for i in range(n)]
        return max(ImageStat.Stat(sg).mean[0] for sg in segs)
    # A single line crossing the frame (a horizon, a colour block) is not crowding.
    # Count how much of the strip's length has strong edges anywhere across its depth.
    def busy_share(strip):
        sw, sh = strip.size
        px = strip.load()
        if sw >= sh:
            hits = sum(1 for x in range(sw) if max(px[x, y] for y in range(sh)) > 40)
            return hits / sw
        hits = sum(1 for y in range(sh) if max(px[x, y] for x in range(sw)) > 40)
        return hits / sh
    edge_ratio = {k: round(busiest(v) / inner, 2) for k, v in strips.items()}
    edge_share = {k: round(busy_share(v) * 100, 1) for k, v in strips.items()}

    flags = []
    empties = [f"row {c['row']} col {c['col']}" for c in grid if c["empty"]]
    if empties:
        flags.append("EMPTY: low-detail cells at " + ", ".join(empties) + ". Check whether the space is intended.")
    if gr > 1.10:
        flags.append(f"CAST: green over red is {gr:.2f}; check for a green cast unless the scene is meant to be green.")
    if br < 0.80:
        flags.append(f"CAST: blue over red is {br:.2f}; check for a yellow or orange cast unless the light is meant to be warm.")
    if br > 1.25:
        flags.append(f"CAST: blue over red is {br:.2f}; check for a cold blue cast.")
    # A white page or poster background is not a blown highlight, so only flag
    # when most of the image is not near white.
    if clipped > 3 and median < 200:
        flags.append(f"HIGHLIGHTS: {clipped}% of pixels are near pure white; look for blown areas.")
    if crushed > 8:
        flags.append(f"SHADOWS: {crushed}% of pixels are near pure black; look for lost shadow detail.")
    crowd = [k for k, v in edge_ratio.items() if v > 2.5 and edge_share[k] >= 3]
    if crowd:
        flags.append("EDGE: busy content touches the " + ", ".join(crowd) + " edge; check margins and cut-off text.")

    return im, edge, {
        "image": {"width": w, "height": h},
        "grid": grid,
        "colour": {"mean_rgb": [round(r), round(g), round(b)], "g_over_r": round(gr, 2), "b_over_r": round(br, 2)},
        "luminance": {"median": median, "p95": p95, "clipped_pct": clipped, "crushed_pct": crushed},
        "edge_detail_ratio": edge_ratio,
        "edge_busy_pct": edge_share,
        "flags": flags,
    }


def make_sheet(im, edge, out):
    w, h = im.size
    cs = max(64, min(512, w // 4, h // 4))
    cand = []
    step = max(1, cs // 2)
    for y in range(0, max(1, h - cs + 1), step):
        for x in range(0, max(1, w - cs + 1), step):
            cand.append((ImageStat.Stat(edge.crop((x, y, x + cs, y + cs))).mean[0], x, y))
    cand.sort(reverse=True)
    picks = []
    for d, x, y in cand:
        if all(abs(x - px) >= cs or abs(y - py) >= cs for _, px, py in picks):
            picks.append((d, x, y))
        if len(picks) == 4:
            break
    full = im.resize((1280, max(1, int(h * 1280 / w))))
    phone = im.resize((390, max(1, int(h * 390 / w))))
    crops = [im.crop((x, y, x + cs, y + cs)).resize((400, 400)) for _, x, y in picks]
    sheet = Image.new("RGB", (1280 + 20 + 820, max(full.height + phone.height + 20, 820)), (128, 128, 128))
    sheet.paste(full, (0, 0))
    sheet.paste(phone, (0, full.height + 20))
    for i, c in enumerate(crops):
        sheet.paste(c, (1300 + (i % 2) * 420, (i // 2) * 420))
    sheet.save(out, quality=88)
    return [(x, y) for _, x, y in picks], cs


def main():
    ap = argparse.ArgumentParser(description="Review sheet and measurements for a design image.")
    ap.add_argument("image")
    ap.add_argument("--out", help="where to save the review sheet (default: <image>_eye.jpg)")
    ap.add_argument("--json", action="store_true", help="print the measurements as JSON")
    a = ap.parse_args()
    stem = os.path.splitext(os.path.basename(a.image))[0]
    out = a.out or os.path.splitext(a.image)[0] + "_eye.jpg"
    if os.path.isdir(out) or out.endswith(os.sep):
        os.makedirs(out, exist_ok=True)
        out = os.path.join(out, stem + "_eye.jpg")
    elif not os.path.splitext(out)[1]:
        out += ".jpg"
    try:
        im, edge, m = analyse(a.image)
    except Exception as e:  # unreadable or unsupported file
        print(f"ERROR: cannot read {a.image}: {e}", file=sys.stderr)
        sys.exit(2)
    crops, cs = make_sheet(im, edge, out)
    m["sheet"] = {"path": out, "crop_origins": crops, "crop_size_px": cs}
    if a.json:
        print(json.dumps(m, indent=1))
        return
    i = m["image"]
    print(f"IMAGE {i['width']}x{i['height']}")
    for row in range(3):
        cells = [c for c in m["grid"] if c["row"] == row]
        print(f"ROW {row} " + " | ".join(
            f"hue {c['hue']} sat {c['saturation']} light {c['lightness']} detail {c['detail']}" + (" EMPTY" if c["empty"] else "")
            for c in cells))
    c, l = m["colour"], m["luminance"]
    print(f"COLOUR mean RGB {c['mean_rgb']}  G/R {c['g_over_r']}  B/R {c['b_over_r']}")
    print(f"LUMINANCE median {l['median']}  p95 {l['p95']}  near-white {l['clipped_pct']}%  near-black {l['crushed_pct']}%")
    print("EDGE busiest part vs inner " + "  ".join(f"{k} {v}" for k, v in m["edge_detail_ratio"].items())
          + " | busy length % " + "  ".join(f"{k} {v}" for k, v in m["edge_busy_pct"].items()))
    for f in m["flags"] or ["no measured flags; still do the visual pass"]:
        print("FLAG " + f if m["flags"] else "NOTE " + f)
    print(f"SHEET {out}  crops at {crops}  crop size {cs}px")


if __name__ == "__main__":
    main()
