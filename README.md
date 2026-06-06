# DhyutimaanCV

> *Dhyutimaan* (द्युतिमान्) — "radiant, illuminating." A four-skill autoresearch pipeline for computer vision research, designed to make experiments transparent, adversarial, and reproducible from the first day.

DhyutimaanCV is a [Claude Skills](https://docs.claude.com/en/docs/build-with-claude/skills) bundle that turns Claude into a structured research collaborator across three CV subdomains:

- **GS** — 3D Gaussian Splatting (3DGS, 2DGS, 4DGS, Mip-Splatting, dynamic GS, language-embedded GS, relightable GS)
- **RECON** — 3D scene reconstruction from 2D images (NeRF and variants, neural SDFs, MVS, SfM, pose-free DUSt3R/MASt3R/VGGT, feed-forward LRM-family)
- **PHYS_AI** — Physical AI and world models (video-diffusion-as-simulator, differentiable physics, sim-to-real, embodied vision, physics-grounded reconstruction)

## The pipeline

Each skill hands off a structured artifact to the next. The contracts are the markdown / JSON files; no skill assumes context beyond what's on disk.

```
                ┌─────────────────────────────┐
                │   literature-survey-cv      │
                │                             │
   user query → │   surveys arXiv / CVPR /    │
                │   GitHub / project pages    │
                │                             │
                │   ↓ cv-knowledge-base.md    │
                └─────────────────────────────┘
                              │
                              ▼
                ┌─────────────────────────────┐
                │     cv-problem-spec         │
                │                             │
                │   forces precision on:      │
                │   • dataset & split         │
                │   • pose source             │
                │   • baselines               │
                │   • falsifiable hypotheses  │
                │                             │
                │   ↓ problem-spec.md         │
                └─────────────────────────────┘
                              │
                              ▼
                ┌─────────────────────────────┐
                │       cv-scaffold           │
                │                             │
                │   generates code wrapping:  │
                │   • gsplat / nerfstudio     │
                │   • DUSt3R / MASt3R / VGGT  │
                │   • small DiT / diffusers   │
                │   smoke-tests before handoff│
                │                             │
                │   ↓ cv_run/outputs/         │
                └─────────────────────────────┘
                              │
                              ▼
                ┌─────────────────────────────┐
                │    cv-analysis-report       │
                │                             │
                │   adversarial reader:       │
                │   • hypothesis verdicts     │
                │   • failure-mode audit      │
                │   • hidden-confound check   │
                │                             │
                │   ↓ analysis-report.md      │
                └─────────────────────────────┘
```

## Skills

| Skill | Reads | Writes |
|---|---|---|
| [`literature-survey-cv`](skills/literature-survey-cv/SKILL.md) | user query, uploaded papers | `cv-knowledge-base.md` |
| [`cv-problem-spec`](skills/cv-problem-spec/SKILL.md) | `cv-knowledge-base.md` (optional), user goals | `problem-spec.md` |
| [`cv-scaffold`](skills/cv-scaffold/SKILL.md) | `problem-spec.md` | `cv_run/` (code + configs + verification harness) |
| [`cv-analysis-report`](skills/cv-analysis-report/SKILL.md) | `cv_run/outputs/*` + `problem-spec.md` | `analysis-report.md` |

## Installation

### Claude.ai (web/desktop)

Each skill ships as a `.skill` file in `dist/`. To install:

1. Open **Settings → Capabilities → Skills** in Claude.ai.
2. Click **Upload skill** and select a `.skill` file from `dist/`.
3. Repeat for all four files.

The skills are independent; you can also use a subset (e.g. just `cv-scaffold` if you already have a spec).

### Claude Code

Place the skill folders under your project's `.claude/skills/` directory, or under `~/.claude/skills/` for global use:

```bash
cp -r skills/* ~/.claude/skills/
```

Claude Code will load them automatically on next launch.

### Anthropic Skills API

Each `.skill` file in `dist/` can be uploaded directly via the [Skills API](https://docs.claude.com/en/api/skills).

## Quickstart

Try the full pipeline in one session:

> *"Survey recent work on Mip-Splatting and 2DGS for outdoor scenes. Then frame a problem to test whether Mip-Splatting actually beats vanilla 3DGS on Mip-NeRF 360 outdoor under matched compute."*

Claude will run `literature-survey-cv` → `cv-problem-spec` and stop, giving you a chance to refine the spec before scaffolding code.

## Design principles

The pipeline is opinionated about a few things common in CV research:

- **Baselines matter more than methods.** Every spec must name a baseline and state whether it's run in matched conditions or cited from a paper. Cited-from-paper comparisons get downgraded verdict confidence in analysis.
- **Evaluation protocol is part of the spec.** Mip-NeRF 360 PSNR depends on split, pose source, downsampling, and which LPIPS network was used. The spec pins all four; the verification harness enforces them.
- **The verification harness is non-negotiable.** Scaffold output that doesn't write a `verification.json` is broken. Analysis without it produces nothing useful.
- **The analysis skill is adversarial.** It checks for train-test view leakage, scale ambiguity, action-conditioning bypass, and ~10 other common CV confounds before declaring a result.
- **Frameworks over from-scratch.** Scaffolds wrap `gsplat`, `nerfstudio`, `diffusers`, `DUSt3R`, etc. — they don't reimplement rasterizers, hash grids, or diffusion samplers.

## Repacking the skills

After editing any `SKILL.md`, regenerate the `.skill` bundles:

```bash
bash scripts/package_all.sh
```

This requires the [skill-creator](https://github.com/anthropics/skills) tooling for `package_skill.py`. If you don't have it, you can `zip -r dist/<skill>.skill skills/<skill>/` manually — `.skill` files are zip archives with `.skill` extension.

## Layout

```
DhyutimaanCV/
├── README.md
├── AGENTS.md              # entry point for agent runtimes
├── CITATION.cff           # academic citation metadata
├── CHANGELOG.md
├── LICENSE                # MIT
├── .gitignore
├── .zenodo.json           # Zenodo DOI metadata
├── .github/
│   └── workflows/
│       └── validate-skills.yml   # CI: validates skills on every PR
├── skills/                # source of truth — edit these
│   ├── literature-survey-cv/SKILL.md
│   ├── cv-problem-spec/SKILL.md
│   ├── cv-scaffold/SKILL.md
│   └── cv-analysis-report/SKILL.md
├── dist/                  # generated .skill bundles
│   ├── literature-survey-cv.skill
│   ├── cv-problem-spec.skill
│   ├── cv-scaffold.skill
│   └── cv-analysis-report.skill
├── docs/
│   ├── verification-json-schema.md
│   └── subdomain-taxonomy.md
├── examples/
│   └── mip-splatting-vs-vanilla-3dgs/   # worked end-to-end example
└── scripts/
    ├── validate_skills.py     # standalone validator (PyYAML only)
    └── package_all.sh          # rebuild dist/ from skills/
```

## Relationship to DhyutimaanPINN

This bundle mirrors the four-stage research pipeline pattern from the PINN autoresearch skills (`literature-survey-pinn`, `pinn-problem-spec`, `pinn-scaffold`, `pinn-analysis-report`). The contracts (markdown handoff files, `verification.json` schema, adversarial analysis posture) are the same. If you use both, the workflow muscle memory transfers.

## License

MIT — see [LICENSE](LICENSE).

## Citation

If DhyutimaanCV helps your research, a footnote is enough:

```
DhyutimaanCV — autoresearch skills for computer vision. <repo URL>
```
