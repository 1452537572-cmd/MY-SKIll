# Local Verification

- Verified at: 2026-08-26
- Package validation: pass
- Trigger evaluation: 11/11 pass; false positives 0; false negatives 0
- Helper unit tests: 7/7 pass（包括真实 alpha、原尺寸、孔洞/环线内部透明、可选 connected-only 和拒绝错误键控背景）
- Root entrypoint isolation: pass via package validator
- Provider-backed single-image regression: pass；详见 `reports/provider-regression.md`
- Provider-backed full-folder batch: **missing evidence**
- Human visual review: **missing evidence**
- Clean archive extraction and package validation: pass（ZIP 解压到独立 `work/install-check-*` 目录后重新校验）
- Agent Skills CLI installation into a real user skill directory: **missing evidence**

Intentional validator warnings: adapters for Claude, generic runtimes, and generic Agent Skills are not declared because the workflow requires Codex built-in `image_gen`.
