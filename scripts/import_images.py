#!/usr/bin/env python3
"""
Extract and convert the 5 source images for Lena Stanski's website to WebP.

Usage:
  # Import from Google Docs export ("File -> Download -> Web Page (.html, zipped)")
  python3 scripts/import_images.py path/to/export.zip

  # Or import from a directory containing the 5 source images
  python3 scripts/import_images.py path/to/images_folder/

  # Generate minimal solid/framed WebP placeholders for layout verification
  python3 scripts/import_images.py --placeholders
"""

from __future__ import annotations

import argparse
import shutil
import struct
import subprocess
import tempfile
import zipfile
import zlib
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
IMG_DIR = ROOT_DIR / "assets" / "img"

TARGETS = {
    "lena-portrait.webp": (680, 966),
    "lena-avatar.webp": (200, 200),
    "sunlight-cover.webp": (380, 560),
    "sunlight-tropes.webp": (399, 501),
    "leya-cover.webp": (400, 400),
}


def get_image_size(path: Path) -> tuple[int, int] | None:
    try:
        out = subprocess.check_output(
            ["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(path)],
            stderr=subprocess.DEVNULL,
            text=True,
        )
    except Exception:
        return None
    w = h = None
    for line in out.splitlines():
        if "pixelWidth:" in line:
            w = int(line.split(":")[1].strip())
        elif "pixelHeight:" in line:
            h = int(line.split(":")[1].strip())
    if w and h:
        return (w, h)
    return None


def convert_to_webp(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.suffix.lower() == ".webp":
        shutil.copy2(src, dst)
        return
    subprocess.run(
        ["cwebp", "-quiet", "-q", "88", str(src), "-o", str(dst)],
        check=True,
    )


def write_png(path: Path, width: int, height: int, bg_rgb: tuple[int, int, int], accent_rgb: tuple[int, int, int]) -> None:
    """Write a minimal flat-bordered editorial placeholder PNG (no AI art)."""
    rows = []
    border = max(6, min(width, height) // 24)
    inner = border + max(3, border // 3)
    for y in range(height):
        row = bytearray([0])  # filter type 0
        for x in range(width):
            if border <= x < width - border and border <= y < height - border:
                if x < inner or x >= width - inner or y < inner or y >= height - inner:
                    row.extend(accent_rgb)
                else:
                    row.extend(bg_rgb)
            else:
                row.extend(bg_rgb)
        rows.append(bytes(row))
    raw = b"".join(rows)

    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(raw, level=6))
        + chunk(b"IEND", b"")
    )
    path.write_bytes(png)


def create_placeholders() -> None:
    palette = {
        "lena-portrait.webp": ((126, 150, 132), (203, 176, 116)),
        "lena-avatar.webp": ((126, 150, 132), (188, 151, 83)),
        "sunlight-cover.webp": ((56, 79, 64), (228, 197, 128)),
        "sunlight-tropes.webp": ((67, 92, 76), (242, 217, 155)),
        "leya-cover.webp": ((59, 82, 67), (228, 197, 128)),
    }
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        for name, (w, h) in TARGETS.items():
            bg, accent = palette[name]
            png_path = tmp_dir / (Path(name).stem + ".png")
            write_png(png_path, w, h, bg, accent)
            convert_to_webp(png_path, IMG_DIR / name)
            print(f"Created placeholder {IMG_DIR / name} ({w}x{h})")


def import_from_source(source: Path) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        work_dir = Path(tmp)
        if source.is_file() and source.suffix.lower() == ".zip":
            with zipfile.ZipFile(source, "r") as zf:
                zf.extractall(work_dir)
            scan_dir = work_dir
        elif source.is_dir():
            scan_dir = source
        else:
            raise SystemExit(f"Unsupported input: {source}")

        candidates: list[tuple[Path, int, int]] = []
        for ext in ("*.png", "*.jpg", "*.jpeg", "*.webp"):
            for img in scan_dir.rglob(ext):
                size = get_image_size(img)
                if size:
                    candidates.append((img, size[0], size[1]))

        if not candidates:
            raise SystemExit("No images found in source.")

        matched: dict[str, Path] = {}

        # 1. Exact filename match if user already named them
        for target_name in TARGETS:
            stem = Path(target_name).stem.lower()
            for img, _, _ in candidates:
                if img.stem.lower() == stem:
                    matched[target_name] = img
                    break

        # 2. Exact pixel dimensions match (Google Docs zipped HTML preserves original sizes)
        for target_name, (tw, th) in TARGETS.items():
            if target_name in matched:
                continue
            for img, w, h in candidates:
                if img in matched.values():
                    continue
                if abs(w - tw) <= 4 and abs(h - th) <= 4:
                    matched[target_name] = img
                    break

        # 3. Aspect-ratio + size-class fallback (skipping wide reference screenshots > 900px)
        for target_name, (tw, th) in TARGETS.items():
            if target_name in matched:
                continue
            target_ratio = tw / th
            best = None
            best_score = 1e9
            for img, w, h in candidates:
                if img in matched.values() or w > 900:
                    continue
                ratio = w / h
                diff = abs(ratio - target_ratio)
                if diff < 0.04:
                    score = diff * 1000 + abs(w - tw) / 100
                    if score < best_score:
                        best_score = score
                        best = img
            if best:
                matched[target_name] = best

        for target_name, src in matched.items():
            dst = IMG_DIR / target_name
            convert_to_webp(src, dst)
            print(f"Imported {src.name} -> {dst.relative_to(ROOT_DIR)}")

        missing = [k for k in TARGETS if k not in matched]
        if missing:
            print("Not matched automatically:", ", ".join(missing))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", nargs="?", help="Path to Google Docs HTML zip export or folder of images")
    parser.add_argument("--placeholders", action="store_true", help="Create temporary editorial WebP placeholders")
    args = parser.parse_args()

    if args.placeholders:
        create_placeholders()
    elif args.source:
        import_from_source(Path(args.source))
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
