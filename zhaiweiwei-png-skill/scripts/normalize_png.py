#!/usr/bin/env python3
"""Validate model transparency and normalize a generated cutout to source dimensions."""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

try:
    from PIL import Image
except ImportError as exc:  # pragma: no cover
    raise SystemExit("Pillow is required: install it with `python -m pip install Pillow`.") from exc


def normalize(
    source: Path,
    generated: Path,
    output: Path,
    *,
    overwrite: bool = False,
    ratio_tolerance: float = 0.005,
) -> dict[str, object]:
    if output.exists() and not overwrite:
        raise FileExistsError(f"Output exists; refusing to overwrite: {output}")

    with Image.open(source) as src:
        source_size = src.size

    with Image.open(generated) as candidate:
        had_alpha = "A" in candidate.getbands() or "transparency" in candidate.info
        rgba = candidate.convert("RGBA")

    if not had_alpha:
        raise ValueError("Generated image has no alpha channel or transparency metadata.")

    alpha_min, alpha_max = rgba.getchannel("A").getextrema()
    if alpha_min == 255:
        raise ValueError("Generated image is fully opaque; background removal was not verified.")
    if alpha_max == 0:
        raise ValueError("Generated image is fully transparent; subject is missing.")

    generated_size = rgba.size
    resized = generated_size != source_size
    if resized:
        source_ratio = source_size[0] / source_size[1]
        generated_ratio = generated_size[0] / generated_size[1]
        relative_error = abs(generated_ratio - source_ratio) / source_ratio
        if relative_error > ratio_tolerance:
            raise ValueError(
                "Generated aspect ratio drifted too far to resize safely: "
                f"source={source_size}, generated={generated_size}, "
                f"relative_error={relative_error:.6f}, tolerance={ratio_tolerance:.6f}"
            )
        rgba = rgba.resize(source_size, Image.Resampling.LANCZOS)

    final_alpha_min, final_alpha_max = rgba.getchannel("A").getextrema()
    if final_alpha_min == 255:
        raise ValueError("Normalized image became fully opaque; transparency was lost.")
    if final_alpha_max == 0:
        raise ValueError("Normalized image became fully transparent; subject was lost.")

    output.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f".{output.stem}-", suffix=".png", dir=output.parent)
    os.close(fd)
    temp_path = Path(temp_name)
    try:
        rgba.save(temp_path, format="PNG", optimize=True)
        with Image.open(temp_path) as check:
            if check.size != source_size or check.mode != "RGBA":
                raise ValueError("Post-save validation failed.")
        os.replace(temp_path, output)
    finally:
        temp_path.unlink(missing_ok=True)

    return {
        "status": "success",
        "source": str(source),
        "generated": str(generated),
        "output": str(output),
        "source_size": list(source_size),
        "generated_size": list(generated_size),
        "output_size": list(source_size),
        "resized": resized,
        "alpha_min": final_alpha_min,
        "alpha_max": final_alpha_max,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--generated", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--ratio-tolerance", type=float, default=0.005)
    parser.add_argument("--report", type=Path)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        result = normalize(
            args.source,
            args.generated,
            args.output,
            overwrite=args.overwrite,
            ratio_tolerance=args.ratio_tolerance,
        )
    except Exception as exc:
        result = {"status": "failed", "error": str(exc)}
        print(json.dumps(result, ensure_ascii=False), file=sys.stderr)
        return 2

    rendered = json.dumps(result, ensure_ascii=False, indent=2)
    print(rendered)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(rendered + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
