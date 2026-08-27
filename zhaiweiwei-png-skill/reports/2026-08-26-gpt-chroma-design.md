# GPT Chroma-Key Background Removal Design

## Decision

Keep Codex built-in GPT `image_gen` as the semantic foreground-isolation engine, but stop asking it to emit alpha directly. In observed provider runs, three direct-transparency attempts produced RGB PNG files with a checkerboard painted into the pixels. The redesigned workflow asks GPT to replace only the external white canvas with a flat chroma key, then converts that key to alpha deterministically.

## Data flow

1. Inspect one local input image and identify fragile subject details such as white text, highlights, glass, holes, and pale materials.
2. Ask GPT to preserve those details and replace only the external background with a uniform key color, normally `#FF00FF`.
3. Validate that enough canvas-border pixels match the requested key.
4. Remove all matching key-colored regions so holes and enclosed background become transparent. The key must therefore be absent from the subject; switch among magenta, green, and cyan after visual inspection.
5. Convert the selected key regions to alpha, decontaminate partially transparent edge colors, resize only when aspect ratio is unchanged, and atomically save an RGBA PNG at the source pixel dimensions.

## Failure handling and tests

Reject ordinary white backgrounds, checkerboards, gradients, missing key coverage, aspect-ratio drift, fully opaque output, or near-total subject deletion. Retry GPT at most twice with a targeted key-background correction, then continue the batch and report failure. Unit fixtures cover real alpha, exact source dimensions, removal of enclosed background, optional connected-only preservation, and rejection of missing chroma borders. Provider-backed validation uses the previously failing `a-亚麻酸` icon before claiming live success.
