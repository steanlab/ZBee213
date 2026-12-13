#!/usr/bin/env python3
"""Converts any PNG/JPG or generates a 3-color BWR calibration card for ZBee213 (250x122)."""
import argparse
import base64
import json
from PIL import Image, ImageDraw

PALETTE = (
    (0, 0, 0),       # 0: Black
    (255, 255, 255), # 1: White
    (210, 0, 0),     # 2 -> mapped to 3 (Red)
)
IDX_MAP = (0, 1, 3)

RESAMPLE_LANCZOS = getattr(getattr(Image, "Resampling", Image), "LANCZOS")
DITHER_FS = getattr(getattr(Image, "Dither", Image), "FLOYDSTEINBERG")


def make_test_card():
    im = Image.new("RGB", (250, 122), (255, 255, 255))
    d = ImageDraw.Draw(im)
    for i, col in enumerate(PALETTE):
        x0 = i * 80 + 5
        d.rectangle([x0, 14, x0 + 76, 107], fill=col)
    d.rectangle([0, 0, 249, 121], outline=(0, 0, 0), width=3)
    # Corner orientation markers: red top-left, black bottom-right
    d.rectangle([5, 5, 21, 21], fill=(210, 0, 0))
    d.rectangle([228, 100, 244, 116], fill=(0, 0, 0))
    return im


def quantize_bwr(im, w, h):
    im = im.convert("RGB").resize((w, h), RESAMPLE_LANCZOS)
    pal_img = Image.new("P", (1, 1))
    flat = [c for rgb in PALETTE for c in rgb] + [0] * (256 - 3) * 3
    pal_img.putpalette(flat)
    q = im.quantize(palette=pal_img, dither=DITHER_FS)
    return [IDX_MAP[v] for v in q.getdata()]


def pack_scanlines(px_list, rot):
    out = bytearray(250 * 32)  # 250 scanlines x 32 bytes (128px @ 2bpp, bits 122..127 pad)
    for scan_y in range(250):
        base = scan_y * 32
        for px in range(122):
            if rot == 1:
                c = px_list[scan_y * 122 + px]
            elif rot == 3:
                c = px_list[(249 - scan_y) * 122 + (121 - px)]
            elif rot == 2:
                c = px_list[px * 250 + (249 - scan_y)]
            else:
                c = px_list[(121 - px) * 250 + scan_y]
            out[base + (px >> 2)] |= (c & 3) << (6 - 2 * (px & 3))
    return bytes(out)


def xor_lines(raw):
    out = bytearray(len(raw))
    prev = bytearray(32)
    for y in range(250):
        b = y * 32
        for i in range(32):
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
    ap.add_argument("--test", action="store_true", help="Generate 3-color BWR calibration card")
    ap.add_argument("--rot", type=int, choices=(0, 90, 180, 270), default=0)
    args = ap.parse_args()

    if not args.test and not args.image:
        ap.error("Pass an image path or --test")

    rot_idx = {0: 0, 90: 1, 180: 2, 270: 3}[args.rot]
    w, h = (122, 250) if rot_idx in (1, 3) else (250, 122)
    im = make_test_card() if args.test else Image.open(args.image)
    px = quantize_bwr(im, w, h)
    comp = lz_compress(xor_lines(pack_scanlines(px, rot_idx)))
    if len(comp) > 12032:
        raise ValueError(f"Too complex ({len(comp)} B > 12032 B)")
    payload = {"custom_image": {"data": base64.b64encode(comp).decode(), "compressed": True, "format": 2}}
    print(f"# Compressed size: {len(comp)} / 12032 bytes")
    print(json.dumps(payload))


if __name__ == "__main__":
    main()