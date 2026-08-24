#!/usr/bin/env python3
"""Prepare one reward image as a centered square transparent PNG."""

from __future__ import annotations

import argparse
import json
from collections import deque
from pathlib import Path
from statistics import median

from PIL import Image


def parse_hex_color(value: str) -> tuple[int, int, int]:
    value = value.strip().lstrip("#")
    if len(value) != 6:
        raise argparse.ArgumentTypeError("background color must be RRGGBB")
    try:
        return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))
    except ValueError as exc:
        raise argparse.ArgumentTypeError("background color must be RRGGBB") from exc


def estimate_corner_color(image: Image.Image) -> tuple[int, int, int]:
    width, height = image.size
    sample = max(1, min(width, height) // 20)
    pixels = image.load()
    colors: list[tuple[int, int, int]] = []
    for x0, y0 in ((0, 0), (width - sample, 0), (0, height - sample), (width - sample, height - sample)):
        for y in range(y0, y0 + sample):
            for x in range(x0, x0 + sample):
                colors.append(pixels[x, y][:3])
    return tuple(round(median(channel)) for channel in zip(*colors))


def color_distance(a: tuple[int, int, int], b: tuple[int, int, int]) -> int:
    return max(abs(a[index] - b[index]) for index in range(3))


def remove_edge_connected_background(
    image: Image.Image,
    background: tuple[int, int, int],
    tolerance: int,
) -> tuple[Image.Image, int]:
    image = image.copy()
    width, height = image.size
    pixels = image.load()
    queue: deque[tuple[int, int]] = deque()
    seen: set[tuple[int, int]] = set()

    for x in range(width):
        queue.append((x, 0))
        queue.append((x, height - 1))
    for y in range(height):
        queue.append((0, y))
        queue.append((width - 1, y))

    removed = 0
    while queue:
        x, y = queue.popleft()
        if (x, y) in seen:
            continue
        seen.add((x, y))
        rgba = pixels[x, y]
        if color_distance(rgba[:3], background) > tolerance:
            continue
        if rgba[3] != 0:
            pixels[x, y] = (rgba[0], rgba[1], rgba[2], 0)
            removed += 1
        if x > 0:
            queue.append((x - 1, y))
        if x + 1 < width:
            queue.append((x + 1, y))
        if y > 0:
            queue.append((x, y - 1))
        if y + 1 < height:
            queue.append((x, y + 1))
    return image, removed


def has_transparency(image: Image.Image) -> bool:
    extrema = image.getchannel("A").getextrema()
    return extrema[0] < 255


def alpha_bbox(image: Image.Image, threshold: int) -> tuple[int, int, int, int] | None:
    alpha = image.getchannel("A").point(lambda value: 255 if value > threshold else 0)
    return alpha.getbbox()


def prepare(args: argparse.Namespace) -> dict[str, object]:
    source = Path(args.input).expanduser().resolve()
    output = Path(args.output).expanduser().resolve()
    if not source.is_file():
        raise ValueError(f"input does not exist: {source}")
    if source == output and not args.allow_overwrite_source:
        raise ValueError("refusing to overwrite source; pass --allow-overwrite-source if intentional")

    with Image.open(source) as opened:
        original_format = opened.format
        image = opened.convert("RGBA")
    original_size = image.size
    removed_pixels = 0
    background = None

    if not has_transparency(image):
        if not args.remove_border_background:
            raise ValueError(
                "input has no transparent pixels; remove complex background first or pass "
                "--remove-border-background for a flat edge-connected background"
            )
        background = args.background_color or estimate_corner_color(image)
        image, removed_pixels = remove_edge_connected_background(image, background, args.tolerance)
        if removed_pixels == 0 or not has_transparency(image):
            raise ValueError("flat background removal did not produce transparency")

    bbox = alpha_bbox(image, args.alpha_threshold)
    if bbox is None:
        raise ValueError("no visible reward content remains after transparency processing")
    cropped = image.crop(bbox)
    content_width, content_height = cropped.size

    if args.size:
        canvas_size = args.size
    else:
        canvas_size = max(original_size)
    if canvas_size < 1:
        raise ValueError("output size must be positive")

    padding = max(1, round(canvas_size * args.padding_ratio))
    available = canvas_size - (padding * 2)
    if available < 1:
        raise ValueError("padding ratio leaves no room for reward content")

    scale = min(available / content_width, available / content_height)
    if not args.upscale:
        scale = min(scale, 1.0)
    new_size = (
        max(1, round(content_width * scale)),
        max(1, round(content_height * scale)),
    )
    if new_size != cropped.size:
        cropped = cropped.resize(new_size, Image.Resampling.LANCZOS)

    canvas = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    position = ((canvas_size - new_size[0]) // 2, (canvas_size - new_size[1]) // 2)
    canvas.alpha_composite(cropped, position)

    final_bbox = alpha_bbox(canvas, args.alpha_threshold)
    if final_bbox is None:
        raise ValueError("prepared image has no visible reward content")
    left, top, right, bottom = final_bbox
    margin = min(left, top, canvas_size - right, canvas_size - bottom)
    if margin < 1:
        raise ValueError("reward content touches the square canvas edge")
    corners = (
        canvas.getpixel((0, 0))[3],
        canvas.getpixel((canvas_size - 1, 0))[3],
        canvas.getpixel((0, canvas_size - 1))[3],
        canvas.getpixel((canvas_size - 1, canvas_size - 1))[3],
    )
    if any(corners):
        raise ValueError("prepared image corners are not transparent")

    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output, format="PNG", optimize=True)
    return {
        "status": "pass",
        "input": str(source),
        "output": str(output),
        "input_format": original_format,
        "input_size": list(original_size),
        "output_size": [canvas_size, canvas_size],
        "content_bbox": list(final_bbox),
        "minimum_margin_px": margin,
        "removed_background_pixels": removed_pixels,
        "estimated_or_selected_background": list(background) if background else None,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="source reward image")
    parser.add_argument("output", help="output .png path")
    parser.add_argument("--size", type=int, help="square output size; default is max source dimension")
    parser.add_argument("--padding-ratio", type=float, default=0.08, help="minimum canvas padding ratio")
    parser.add_argument("--alpha-threshold", type=int, default=8, help="alpha threshold used for content bounds")
    parser.add_argument("--remove-border-background", action="store_true", help="remove a flat background connected to image edges")
    parser.add_argument("--background-color", type=parse_hex_color, help="flat background color as RRGGBB")
    parser.add_argument("--tolerance", type=int, default=32, help="per-channel flat background tolerance")
    parser.add_argument("--upscale", action="store_true", help="allow enlarging reward content")
    parser.add_argument("--allow-overwrite-source", action="store_true", help="allow input and output to be the same file")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if not 0 <= args.padding_ratio < 0.5:
        parser.error("--padding-ratio must be in [0, 0.5)")
    if not 0 <= args.alpha_threshold <= 254:
        parser.error("--alpha-threshold must be in [0, 254]")
    if not 0 <= args.tolerance <= 255:
        parser.error("--tolerance must be in [0, 255]")
    try:
        report = prepare(args)
    except Exception as exc:
        report = {"status": "fail", "error": str(exc)}
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 1
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
