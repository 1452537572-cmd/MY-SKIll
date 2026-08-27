#!/usr/bin/env python3
"""Apply a GPT-produced semantic alpha matte while preserving source RGB pixels."""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

try:
    import numpy as np
    from PIL import Image
except ImportError as exc:  # pragma: no cover
    raise SystemExit("Pillow and NumPy are required.") from exc


def _border_values(alpha: np.ndarray) -> np.ndarray:
    if alpha.shape[0] == 1:
        return alpha[0]
    if alpha.shape[1] == 1:
        return alpha[:, 0]
    return np.concatenate((alpha[0], alpha[-1], alpha[1:-1, 0], alpha[1:-1, -1]))


def apply_mask(
    source: Path,
    mask: Path,
    output: Path,
    *,
    invert: bool = False,
    overwrite: bool = False,
    ratio_tolerance: float = 0.01,
    max_bright_border_fraction: float = 0.35,
) -> dict[str, object]:
    """Use only the generated matte's opacity; never use its RGB for the result."""
    if output.exists() and not overwrite:
        raise FileExistsError(f"Output exists; refusing to overwrite: {output}")

    with Image.open(source) as src_image:
        source_rgba = src_image.convert("RGBA")
    source_size = source_rgba.size

    with Image.open(mask) as mask_image:
        mask_size = mask_image.size
        if "A" in mask_image.getbands():
            mask_alpha = mask_image.getchannel("A")
            alpha_min, alpha_max = mask_alpha.getextrema()
            if alpha_min < 255 and alpha_max > 0:
                matte = mask_alpha
                mask_kind = "embedded-alpha"
            else:
                matte = mask_image.convert("L")
                mask_kind = "grayscale-matte"
        else:
            matte = mask_image.convert("L")
            mask_kind = "grayscale-matte"

    if mask_size != source_size:
        source_ratio = source_size[0] / source_size[1]
        mask_ratio = mask_size[0] / mask_size[1]
        relative_error = abs(mask_ratio - source_ratio) / source_ratio
        if relative_error > ratio_tolerance:
            raise ValueError(
                f"Mask aspect ratio drifted: source={source_size}, mask={mask_size}."
            )
        matte = matte.resize(source_size, Image.Resampling.LANCZOS)

    generated_alpha = np.asarray(matte, dtype=np.uint8)
    if invert:
        generated_alpha = 255 - generated_alpha

    alpha_min = int(generated_alpha.min())
    alpha_max = int(generated_alpha.max())
    if alpha_min == 255:
        raise ValueError("Mask is fully foreground; no background would be removed.")
    if alpha_max == 0:
        raise ValueError("Mask is fully background; the subject would be removed.")

    bright_border_fraction = float(np.mean(_border_values(generated_alpha) >= 192))
    if bright_border_fraction > max_bright_border_fraction:
        raise ValueError(
            "Mask marks too much canvas border as foreground: "
            f"fraction={bright_border_fraction:.3f}, allowed={max_bright_border_fraction:.3f}."
        )

    source_pixels = np.asarray(source_rgba, dtype=np.uint8).copy()
    source_alpha = source_pixels[:, :, 3]
    final_alpha = np.minimum(source_alpha, generated_alpha)
    visible_fraction = float(np.mean(final_alpha > 0))
    transparent_fraction = float(np.mean(final_alpha < 255))
    if visible_fraction < 0.01:
        raise ValueError("Mask removed the entire subject or nearly the entire image.")
    if transparent_fraction < 0.01:
        raise ValueError("Mask produced no meaningful transparency.")

    # Critical invariant: preserve every RGB byte from the original image.
    # Only alpha is replaced/combined with the semantic matte.
    source_pixels[:, :, 3] = final_alpha

    output.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f".{output.stem}-", suffix=".png", dir=output.parent)
    os.close(fd)
    temp_path = Path(temp_name)
    try:
        Image.fromarray(source_pixels, mode="RGBA").save(temp_path, format="PNG", optimize=True)
        with Image.open(temp_path) as check:
            if check.mode != "RGBA" or check.size != source_size:
                raise ValueError("Post-save RGBA or dimension validation failed.")
        os.replace(temp_path, output)
    finally:
        temp_path.unlink(missing_ok=True)

    return {
        "status": "success",
        "source": str(source),
        "mask": str(mask),
        "output": str(output),
        "mask_kind": mask_kind,
        "source_size": list(source_size),
        "mask_size": list(mask_size),
        "output_size": list(source_size),
        "alpha_min": int(final_alpha.min()),
        "alpha_max": int(final_alpha.max()),
        "transparent_fraction": round(transparent_fraction, 6),
        "rgb_source_preserved": True,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--mask", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--invert", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--ratio-tolerance", type=float, default=0.01)
    parser.add_argument("--max-bright-border-fraction", type=float, default=0.35)
    parser.add_argument("--report", type=Path)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        result = apply_mask(
            args.source,
            args.mask,
            args.output,
            invert=args.invert,
            overwrite=args.overwrite,
            ratio_tolerance=args.ratio_tolerance,
            max_bright_border_fraction=args.max_bright_border_fraction,
        )
    except Exception as exc:
        print(json.dumps({"status": "failed", "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2

    rendered = json.dumps(result, ensure_ascii=False, indent=2)
    print(rendered)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(rendered + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
