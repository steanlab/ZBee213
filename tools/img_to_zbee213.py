#!/usr/bin/env python3
"""Converts any PNG/JPG or generates a 3-color BWR / 4-color BWRY calibration card for ZBee213."""
import argparse
import base64
import json
from PIL import Image, ImageDraw

PALETTE_BWR = (
    (0, 0, 0),       # 0: Black
    (255, 255, 255), # 1: White
    (210, 0, 0),     # 2 -> mapped to 3 (Red)
)
IDX_MAP_BWR = (0, 1, 3)

PALETTE_BWRY = (
    (0, 0, 0),       # 0: Black
    (255, 255, 255), # 1: White
    (255, 210, 0),   # 2: Yellow
    (210, 0, 0),     # 3: Red
)
IDX_MAP_BWRY = (0, 1, 2, 3)

PANEL_SPECS = {
    "213":     (250, 122, 32),  # 250 scanlines x 32 bytes (128px @ 2bpp, bits 122..127 pad)
    "mfn":     (212, 104, 26),  # 212 scanlines x 26 bytes (104px @ 2bpp, exact)
    "polaris": (250, 122, 32),  # Polaris Pro 230SQ-N (122x250 BWRY, same 250x32 scanlines)
}

RESAMPLE_LANCZOS = getattr(getattr(Image, "Resampling", Image), "LANCZOS")
DITHER_FS = getattr(getattr(Image, "Dither", Image), "FLOYDSTEINBERG")


def make_test_card(long_px=250, short_px=122, bwry=False):
    palette = PALETTE_BWRY if bwry else PALETTE_BWR
    im = Image.new("RGB", (long_px, short_px), (255, 255, 255))
    d = ImageDraw.Draw(im)
    bar_w = (long_px - 16) // len(palette)
    for i, col in enumerate(palette):
        x0 = i * (bar_w + 3) + 5
        d.rectangle([x0, 14, x0 + bar_w - 2, short_px - 15], fill=col)
    d.rectangle([0, 0, long_px - 1, short_px - 1], outline=(0, 0, 0), width=3)
    # Corner orientation markers: red top-left, black bottom-right (+ yellow top-right on BWRY)
    d.rectangle([5, 5, 21, 21], fill=(210, 0, 0))
    if bwry:
        d.rectangle([long_px - 22, 5, long_px - 6, 21], fill=(255, 210, 0))
    d.rectangle([long_px - 22, short_px - 22, long_px - 6, short_px - 6], fill=(0, 0, 0))
    return im


def quantize_palette(im, w, h, palette, idx_map):
    im = im.convert("RGB").resize((w, h), RESAMPLE_LANCZOS)
    pal_img = Image.new("P", (1, 1))
    flat = [c for rgb in palette for c in rgb] + [0] * (256 - len(palette)) * 3
    pal_img.putpalette(flat)
    q = im.quantize(palette=pal_img, dither=DITHER_FS)
    return [idx_map[v] for v in q.getdata()]


def pack_scanlines(px_list, rot, long_px=250, short_px=122, row_b=32):
    out = bytearray(long_px * row_b)
    for scan_y in range(long_px):
        base = scan_y * row_b
        for px in range(short_px):
            if rot == 1:
                c = px_list[scan_y * short_px + px]
            elif rot == 3:
                c = px_list[(long_px - 1 - scan_y) * short_px + (short_px - 1 - px)]
            elif rot == 2:
                c = px_list[px * long_px + (long_px - 1 - scan_y)]
            else:
                c = px_list[(short_px - 1 - px) * long_px + scan_y]
            out[base + (px >> 2)] |= (c & 3) << (6 - 2 * (px & 3))
    return bytes(out)


def xor_lines(raw, lines=250, row_b=32):
    out = bytearray(len(raw))
    prev = bytearray(row_b)
    for y in range(lines):
        b = y * row_b
        for i in range(row_b):
            v = raw[b + i]
            out[b + i] = v ^ prev[i]
            prev[i] = v
    return bytes(out)


def lz_compress(src):
    n = len(src)
    head = [-1] * 4096
    out = bytearray()
    anchor = pos = 0

    def push_len(v):
        while v >= 255:
            out.append(255)
            v -= 255
        out.append(v)

    while pos + 4 <= n:
        h = ((int.from_bytes(src[pos : pos + 4], "little") * 2654435761) >> 20) & 0xFFF
        m = head[h]
        head[h] = pos
        if m >= 0 and 1 <= pos - m <= 2048 and src[m : m + 4] == src[pos : pos + 4]:
            ml = 4
            while pos + ml < n and src[m + ml] == src[pos + ml]:
                ml += 1
            lit = pos - anchor
            ml_c = ml - 4
            out.append(((15 if lit >= 15 else lit) << 4) | (15 if ml_c >= 15 else ml_c))
            if lit >= 15:
                push_len(lit - 15)
            out.extend(src[anchor:pos])
            off = pos - m
            out.extend((off & 0xFF, (off >> 8) & 0xFF))
            if ml_c >= 15:
                push_len(ml_c - 15)
            for i in range(pos + 1, min(pos + ml, n - 3)):
                hi = ((int.from_bytes(src[i : i + 4], "little") * 2654435761) >> 20) & 0xFFF
                head[hi] = i
            pos += ml
            anchor = pos
            continue
        pos += 1

    rem = n - anchor
    if rem > 0:
        out.append((15 if rem >= 15 else rem) << 4)
        if rem >= 15:
            push_len(rem - 15)
        out.extend(src[anchor:n])
    return bytes(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image", nargs="?", help="Input PNG/JPG")
    ap.add_argument("--test", action="store_true", help="Generate BWR/BWRY calibration card")
    ap.add_argument("--panel", choices=tuple(PANEL_SPECS.keys()), default="213", help="Target panel geometry (213=250x122, mfn=212x104, polaris=250x122 BWRY)")
    ap.add_argument("--palette", choices=("auto", "bwr", "bwry"), default="auto", help="Color palette (auto chooses bwry for polaris)")
    ap.add_argument("--rot", type=int, choices=(0, 90, 180, 270), default=0)
    args = ap.parse_args()

    if not args.test and not args.image:
        ap.error("Pass an image path or --test")

    use_bwry = (args.palette == "bwry") or (args.palette == "auto" and args.panel == "polaris")
    palette = PALETTE_BWRY if use_bwry else PALETTE_BWR
    idx_map = IDX_MAP_BWRY if use_bwry else IDX_MAP_BWR

    long_px, short_px, row_b = PANEL_SPECS[args.panel]
    rot_idx = {0: 0, 90: 1, 180: 2, 270: 3}[args.rot]
    w, h = (short_px, long_px) if rot_idx in (1, 3) else (long_px, short_px)
    im = make_test_card(long_px, short_px, bwry=use_bwry) if args.test else Image.open(args.image)
    px = quantize_palette(im, w, h, palette, idx_map)
    comp = lz_compress(xor_lines(pack_scanlines(px, rot_idx, long_px, short_px, row_b), long_px, row_b))
    if len(comp) > 12032:
        raise ValueError(f"Too complex ({len(comp)} B > 12032 B)")
    payload = {"custom_image": {"data": base64.b64encode(comp).decode(), "compressed": True, "format": 2}}
    print(f"# Compressed size: {len(comp)} / 12032 bytes ({args.panel}: {w}x{h}, {'BWRY' if use_bwry else 'BWR'})")
    print(json.dumps(payload))


if __name__ == "__main__":
    main()