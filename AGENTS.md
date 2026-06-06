# AGENTS.md — DhyutimaanCV

This file is the entry point for agent runtimes (Claude Code, Cursor, Antigravity, Aider, …) working in this repository. It describes what's here, how the skills compose, and the conventions every agent should follow.

## What this repo is

A four-skill autoresearch pipeline for computer vision research across three subdomains:

- **GS** — 3D Gaussian Splatting (3DGS, 2DGS, 4DGS, Mip-Splatting, dynamic GS, …)
- **RECON** — 3D scene reconstruction from 2D images (NeRF, neural SDF, MVS, SfM, DUSt3R / MASt3R / VGGT, LRM-family feed-forward)
- **PHYS_AI** — Physical AI and world models (video-diffusion-as-simulator, differentiable physics, sim-to-real, embodied vision, PhysGaussian)

The skills are intended to be invoked by Claude (or any Skills-API-compatible agent). They do not run anything on their own; they instruct an agent how to conduct each phase of a CV research project.

## The four skills

| Skill | Phase | Reads | Writes |
|---|---|---|---|
| `literature-survey-cv` | survey | user query, uploaded papers | `cv-knowledge-base.md` |
| `cv-problem-spec` | spec | `cv-knowledge-base.md` (optional) | `problem-spec.md` |
| `cv-scaffold` | implementation | `problem-spec.md` | `cv_run/` (code + `verification.json` schema) |
| `cv-analysis-report` | analysis | `cv_run/outputs/` + `problem-spec.md` | `analysis-report.md` |

Each skill is **independent**. A user can start at any phase if they already have the upstream artifact. Agents must not invoke the next skill automatically — the user reviews each artifact before moving on.

## Conventions every agent must follow

### Contract files

These filenames are the contracts between phases. Do not rename them.

- `cv-knowledge-base.md` — survey output, problem-spec input
- `problem-spec.md` — spec output, scaffold input
- `verification.json` — scaffold output, analysis input (schema in `docs/verification-json-schema.md`)
- `analysis-report.md` — final deliverable

### Section headers in artifacts

Downstream skills parse artifact section headers. They are part of the contract; do not rename or reorder them. The expected headers are documented inside each `SKILL.md`.

### Verification harness is non-negotiable

Any scaffold output that does not produce a `verification.json` is incomplete. The analysis skill refuses to run without it. The schema is in `docs/verification-json-schema.md`.

### Adversarial analysis

The analysis skill is intentionally adversarial. Agents must not soften its findings to please the user. A failed hypothesis honestly reported is more valuable than a passed hypothesis built on a confound.

## Source of truth

`skills/<name>/SKILL.md` is the source of truth. `dist/<name>.skill` files are generated artifacts.

After editing any `SKILL.md`:
```bash
python scripts/validate_skills.py    # must pass before committing
bash scripts/package_all.sh          # rebuilds dist/
```

CI runs both on every PR.

## Where to look

- `README.md` — user-facing overview, install instructions, design principles
- `skills/` — the four SKILL.md files (the source of truth)
- `dist/` — packaged `.skill` bundles for Claude.ai upload
- `docs/` — verification.json schema, subdomain taxonomy reference
- `examples/` — one worked end-to-end run per subdomain
- `scripts/` — validator and packager
- `CHANGELOG.md` — version history
- `CITATION.cff` — citation metadata

## Sibling bundles

This bundle belongs to the Dhyutimaan family:

- **DhyutimaanPI** — Physics-Informed Neural Networks
- **DhyutimaanCV** — this bundle
- **DhyutimaanForensics** — media forensics (detection, localization, watermarking, provenance)

The contracts (`*-knowledge-base.md` → `problem-spec.md` → `verification.json` → `analysis-report.md`) and adversarial-analysis posture are identical across all three. Pattern-matching between bundles is encouraged.

## What agents should NOT do

- Do not edit `dist/*.skill` directly — regenerate from `skills/`.
- Do not reorder or rename artifact section headers.
- Do not invoke downstream skills automatically; the user reviews each artifact first.
- Do not soften adversarial findings in `analysis-report.md` to please the user.
- Do not hand-roll metric implementations (PSNR, SSIM, LPIPS, Chamfer) — use canonical libraries; cite versions.
- Do not skip the `verification.json` even when the user asks to "just train and we'll figure out evaluation later." The skill explicitly refuses this.
