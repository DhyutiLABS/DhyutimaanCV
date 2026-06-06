# Changelog

All notable changes to DhyutimaanCV will be documented in this file. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] — 2026-06-06

Initial public release.

### Added
- Four-skill autoresearch pipeline for CV research:
  - `literature-survey-cv` — structured surveys with explicit subdomain routing (GS / RECON / PHYS_AI) and benchmark-aware taxonomy.
  - `cv-problem-spec` — turns informal CV requests into falsifiable problem specifications with pinned evaluation protocols, pose sources, baselines, and metric implementations.
  - `cv-scaffold` — generates runnable codebases wrapping `gsplat`, `nerfstudio`, `DUSt3R`/`MASt3R`/`VGGT`, `diffusers` + small DiT. Smoke-tested before handoff.
  - `cv-analysis-report` — adversarial reader of CV training runs; walks hypothesis verdicts, failure-mode audit, hidden-confound detection.
- Repository scaffolding: `README.md`, `AGENTS.md`, `LICENSE` (MIT), `CITATION.cff`, `.zenodo.json`, `.gitignore`.
- Standalone skill validator (`scripts/validate_skills.py`) with no external dependencies beyond PyYAML.
- Build/packaging script (`scripts/package_all.sh`) producing `.skill` bundles in `dist/`.
- GitHub Actions CI workflow that validates all skills and verifies `.skill` bundles on every push and PR.
- Documentation (`docs/`): `verification-json-schema.md`, `subdomain-taxonomy.md`.
- Worked example (`examples/mip-splatting-vs-vanilla-3dgs/`).

[Unreleased]: https://github.com/DhyutiLABS/DhyutimaanCV/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/DhyutiLABS/DhyutimaanCV/releases/tag/v0.1.0
