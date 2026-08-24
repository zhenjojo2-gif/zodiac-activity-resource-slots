#!/usr/bin/env python3
"""Audit reward PNGs for square dimensions and transparent backgrounds."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image


def collect_images(inputs: list[str]) -> list[Path]:
    images: set[Path] = set()
    for item in inputs:
        path = Path(item).expanduser().resolve()
        if path.is_dir():
            images.update(candidate for candidate in path.rglob("*.png") if candidate.is_file())
        elif path.is_file():
            images.add(path)
    return sorted(images)


def audit(path: Path, alpha_threshold: int, min_margin: int) -> dict[str, object]:
    errors: list[str] = []
    try:
        with Image.open(path) as opened:
            image_format = opened.format
            source_mode = opened.mode
            image = opened.convert("RGBA")
    except Exception as exc:
        return {"path": str(path), "status": "fail", "errors": [f"cannot open image: {exc}"]}

    width, height = image.size
    if image_format != "PNG":
        errors.append(f"format is {image_format}, expected PNG")
    if width != height:
        errors.append(f"dimensions are {width}x{height}, expected square")
    if "A" not in source_mode and source_mode != "P":
        errors.append(f"source mode {source_mode} has no alpha channel")

    alpha = image.getchannel("A")
    alpha_min, alpha_max = alpha.getextrema()
    if alpha_min == 255:
        errors.append("image has no transparent pixels")
    if alpha_max <= alpha_threshold:
        errors.append("image has no visible reward content")

    mask = alpha.point(lambda value: 255 if value > alpha_threshold else 0)
    bbox = mask.getbbox()
    margin = None
    if bbox is not None:
        left, top, right, bottom = bbox
        margin = min(left, top, width - right, height - bottom)
        if margin < min_margin:
            errors.append(f"visible content margin is {margin}px, expected at least {min_margin}px")

    corners = {
        "top_left": image.getpixel((0, 0))[3],
        "top_right": image.getpixel((width - 1, 0))[3],
        "bottom_left": image.getpixel((0, height - 1))[3],
        "bottom_right": image.getpixel((width - 1, height - 1))[3],
    }
    opaque_corners = [name for name, alpha_value in corners.items() if alpha_value > alpha_threshold]
    if opaque_corners:
        errors.append("non-transparent corners: " + ", ".join(opaque_corners))

    return {
        "path": str(path),
        "status": "fail" if errors else "pass",
        "format": image_format,
        "source_mode": source_mode,
        "size": [width, height],
        "alpha_extrema": [alpha_min, alpha_max],
        "content_bbox": list(bbox) if bbox else None,
        "minimum_margin_px": margin,
        "errors": errors,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", help="PNG files or directories to audit recursively")
    parser.add_argument("--alpha-threshold", type=int, default=8)
    parser.add_argument("--min-margin", type=int, default=1)
    parser.add_argument("--report", help="optional JSON report path")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if not 0 <= args.alpha_threshold <= 254:
        parser.error("--alpha-threshold must be in [0, 254]")
    if args.min_margin < 0:
        parser.error("--min-margin must be non-negative")

    paths = collect_images(args.paths)
    results = [audit(path, args.alpha_threshold, args.min_margin) for path in paths]
    failures = sum(result["status"] == "fail" for result in results)
    report = {
        "status": "pass" if paths and failures == 0 else "fail",
        "checked": len(paths),
        "passed": len(paths) - failures,
        "failed": failures,
        "images": results,
    }
    payload = json.dumps(report, ensure_ascii=False, indent=2)
    print(payload)
    if args.report:
        report_path = Path(args.report).expanduser().resolve()
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(payload + "\n", encoding="utf-8")
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
