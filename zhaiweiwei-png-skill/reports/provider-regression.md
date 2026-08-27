# Provider Regression Evidence

- Tested at: 2026-08-26
- Provider path: Codex built-in GPT `image_gen`
- Case: illustrated icon with Chinese white text, white highlights, blue molecular spheres, sparkles, and enclosed orbit regions
- Prior failure: three direct-transparency attempts produced RGB PNG files with a checkerboard painted into pixels; alpha validation rejected all three
- v1.1 method: GPT replaced only the external canvas with a flat magenta key; `chroma_to_alpha.py` converted all key regions to alpha and propagated nearby foreground colors to suppress spill

## Machine evidence

- GPT key-background border match: `1.0`
- Source dimensions: `1254 × 1254`
- Output dimensions: `1254 × 1254`
- Output mode: `RGBA`
- Alpha range: `0–255`
- Pixels affected by alpha conversion: `0.700034`
- Enclosed orbit background: transparent
- White text and highlights: retained
- Result: **pass for this single provider-backed case**

## Evidence boundary

This proves the redesigned GPT-plus-chroma workflow for one previously failing illustration. It does not prove a full-folder success rate, broad photo performance, human blind-review superiority, or robustness for glass, smoke, hair, or subjects containing every available key color. Those remain **missing evidence**.

