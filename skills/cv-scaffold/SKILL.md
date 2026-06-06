---
name: cv-scaffold
description: Generate verifiable computer vision research code from a problem-spec.md file. Use whenever the user wants to implement, scaffold, build, code up, or set up a CV experiment in 3D Gaussian Splatting (3DGS, 2DGS, Mip-Splatting, dynamic 4DGS, language or feature GS), 3D scene reconstruction from 2D images (NeRF, Instant-NGP, Mip-NeRF, Zip-NeRF via nerfstudio; neural SDFs like NeuS and Neuralangelo; MVS via COLMAP or OpenMVS; pose-free with DUSt3R, MASt3R, VGGT; feed-forward LRM-family), or Physical AI and world models (action-conditioned video diffusion, differentiable physics, sim-to-real pipelines, physics-grounded reconstruction). Also trigger when the user asks for a PyTorch implementation, a gsplat training script, a nerfstudio config, a COLMAP preprocessing pipeline, an evaluation harness for PSNR or SSIM or LPIPS or Chamfer or F-score, or wants to swap baselines or backbones. Produces a self-contained Python codebase with data loading, model, training loop, inference, and a verification harness.
---

# CV Scaffold

This skill generates working, verifiable CV research code from a `problem-spec.md`. The codebase must run end-to-end on the spec's hardware target and must compute the spec's evaluation metrics in a verification harness — never trust the training loss as a proxy for success.

The default approach is **a thin wrapper around a well-maintained framework** (gsplat for GS, nerfstudio for NeRF-family, DUSt3R/MASt3R checkpoints for pose-free, official model code for LRM-family, a small DiT for video world models). The skill should not reinvent rasterizers, hash grids, or diffusion samplers — those live in the framework. The skill's job is to wire the spec's specific data, baselines, hypotheses, and metrics into a runnable, reproducible experiment.

## When to use this skill

Trigger when:

- The user has a `problem-spec.md` (or clear equivalent) and wants the implementation
- The user asks to "scaffold", "implement", "build", or "code up" a CV experiment
- The user wants to swap backends (e.g., gsplat → original 3DGS, or nerfacto → Zip-NeRF)
- The user wants to extend an existing experiment with a specific variant (Mip-Splatting, depth supervision, pose-free input)

Do not trigger for problem framing (use `cv-problem-spec`) or for analysis of already-trained models (use `cv-analysis-report`).

## Backend selection

Read the spec's Section 0 (Subdomain) and Section 5 (Architecture). Choose backend accordingly. If the spec is silent, default per subdomain and tell the user why.

**GS subdomain**
- **`gsplat`** (default) — Nerfstudio team's gsplat library. Best-maintained, easiest to extend, supports Mip-Splatting and several variants out of the box.
- **`inria-3dgs`** (alternate) — original Inria reference. Use when reproducing the original paper exactly or when a published comparison was done with it.
- **`brush`** (alternate) — Rust-based, fast. Use when training speed matters and the user doesn't need to modify the rasterizer.

**RECON subdomain**
- **`nerfstudio`** (default for NeRF-family) — config-driven, supports nerfacto, instant-ngp, mipnerf, splatfacto, etc. Handles data conversion from COLMAP, Polycam, Record3D.
- **`neus` / `neuralangelo`** (for neural SDFs) — use the official implementations; neuralangelo needs ≥24GB VRAM.
- **`dust3r` / `mast3r` / `vggt`** (for pose-free) — checkpoint inference only; no training in v1. Output: point cloud + poses that can feed into nerfstudio or gsplat.
- **`colmap` / `glomap` / `hloc`** (for SfM frontend) — use Glomap when global SfM matters (faster than COLMAP on large scenes).
- **`lrm-family`** (for feed-forward 3D) — TripoSR, InstantMesh, GS-LRM: checkpoint inference only; full retraining is out of scope for a first iteration.

**PHYS_AI subdomain**
- **`small-dit` + `diffusers`** (default for video world models) — start small (≤500M params) so it actually trains in the spec's compute budget.
- **`mitsuba3` + `gsplat`** (for differentiable physics + rendering) — Mitsuba 3 for physics-aware rendering; gsplat for the appearance representation.
- **`difftaichi` / `brax` / `mujoco-mjx`** (for differentiable physics simulators).
- **`habitat-sim` / `isaac-lab`** (for embodied data generation).

If the user has not specified, pick the default and offer to also emit a comparison setup as a second config.

## Output structure

Generate the following layout in the working directory. Names matter — downstream skills (analysis, reporting) look for them.

```
cv_run/
├── README.md            # How to install, how to run, what hardware is needed
├── requirements.txt     # Pinned deps (framework + version)
├── data/
│   └── prepare.py       # Dataset download / preprocessing (COLMAP, DUSt3R, etc.)
├── configs/
│   ├── main.yaml        # The primary experiment (from spec Section 5)
│   └── baselines/       # One config per baseline in spec Section 6
├── src/
│   ├── dataset.py       # Data loading, image/pose handling, masks
│   ├── model.py         # Model definition or framework wrapper
│   ├── train.py         # Training loop with structured logging
│   ├── render.py        # Inference / novel-view synthesis / rollout
│   └── verify.py        # Verification harness: computes spec metrics
├── run.py               # Top-level entry point
└── outputs/             # Created at runtime
    ├── training_log.csv      # Per-step loss components and learning rates
    ├── checkpoints/
    ├── renders/             # Test-view renders (PNG)
    ├── metrics.json         # Per-scene, per-view metric values
    └── verification.json    # Hypothesis verdicts (analysis skill reads this)
```

Every file must be self-contained and runnable. Imports at the top, no hidden dependencies. Pin framework versions.

## Workflow

### Step 1: Read the spec

Read `problem-spec.md` from the working directory. If it does not exist, ask the user for it before generating any code — do not hallucinate a spec. Extract:

- Subdomain (Section 0) → backend choice
- Task and evaluation protocol (Section 2) → verification harness
- Inputs and representation (Section 3) → dataset.py
- Reference / ground truth (Section 4) → metric computation
- Architecture and training plan (Section 5) → configs/main.yaml
- Baselines (Section 6) → configs/baselines/
- Hypotheses (Section 7) → verify.py verdict logic
- Success criteria (Section 8) → verify.py thresholds
- Failure modes (Section 9) → diagnostic plots in verify.py

If any of these are vague or missing, stop and ask. Do not paper over a vague spec by guessing.

### Step 2: Pin dependencies

Write `requirements.txt` with exact versions. For CV frameworks this matters — gsplat 1.x vs 2.x have different APIs; nerfstudio versions move quickly; DUSt3R depends on a specific torch/CUDA combo. Examples of safe pins (update to current at time of generation; verify by searching):

- `gsplat==1.x.x` (check current)
- `nerfstudio==1.x.x`
- `torch>=2.1.0`
- `lpips==0.1.4` (and note whether VGG or AlexNet is used)
- `pycolmap==0.x`

If you're unsure of the current stable version, search before pinning. Do not invent version numbers.

### Step 3: Implement the data pipeline

`data/prepare.py` handles whatever preprocessing the spec requires:

- For COLMAP-from-images: run COLMAP feature_extractor, exhaustive_matcher, mapper. Or call hloc. Or call Glomap.
- For DUSt3R/MASt3R/VGGT: load checkpoint, run inference, save in nerfstudio-compatible format.
- For NeRF Synthetic / Mip-NeRF 360 / Tanks and Temples: write the standard download + format conversion.
- For Habitat / Isaac Lab rollouts: write the rollout collection script with a seed and an action schedule.

Save processed data into a canonical layout (`transforms.json` for NeRF-style, or framework-specific). Always save the split definition (train/val/test view indices) into a JSON file so the verification harness can recover it.

### Step 4: Implement the model / framework wrapper

For GS and NeRF-family: usually a thin wrapper around the chosen framework that exposes a `train()` and `render(view)` interface. Do not reimplement the rasterizer or the hash grid.

For pose-free: just call the pretrained checkpoint and save outputs.

For LRM-family: same — checkpoint inference.

For world models: implement the DiT (or use a `diffusers` template) at the size the spec dictates. Action conditioning typically goes in as additional tokens or via cross-attention; document the choice.

### Step 5: Implement the training loop

`src/train.py` writes `outputs/training_log.csv` with one row per logged step. Columns must include:

- `step`
- Every loss component separately (`loss_l1`, `loss_ssim`, `loss_depth`, etc.) — never just `total_loss`
- Learning rates for each parameter group
- Number of gaussians (for GS) / occupancy grid stats (for NeRF) / token count (for world models)
- Wall time per step

Checkpoint at regular intervals into `outputs/checkpoints/`. Save a final checkpoint always.

### Step 6: Implement inference / rendering

`src/render.py` renders all test views (or rolls out world-model predictions for held-out actions) and saves them as PNGs to `outputs/renders/`. For each, also save the GT image (if available) side-by-side for visual inspection.

### Step 7: Implement the verification harness

This is the most important file in the scaffold. `src/verify.py` reads the spec implicitly (via configs) and produces `outputs/verification.json` with this exact structure:

```json
{
  "spec_path": "problem-spec.md",
  "task": "novel_view_synthesis",
  "subdomain": "GS",
  "dataset": "mip_nerf_360",
  "split": "standard_1in8_holdout",
  "metrics_per_view": [
    {"view_id": "DSC00031", "psnr": 27.34, "ssim": 0.832, "lpips_vgg": 0.183}
  ],
  "metrics_aggregate": {
    "psnr_mean": 27.21, "psnr_std": 0.84,
    "ssim_mean": 0.83,
    "lpips_vgg_mean": 0.186
  },
  "diagnostics": {
    "train_view_psnr_mean": 31.5,
    "train_test_psnr_gap": 4.3,
    "n_gaussians_final": 1872432,
    "render_fps_at_eval_resolution": 142
  },
  "hypothesis_verdicts": [
    {
      "id": "H1",
      "statement": "Mip-Splatting reduces PSNR drop ...",
      "measured": 0.6,
      "threshold": 0.5,
      "direction": ">=",
      "verdict": "confirmed",
      "notes": "Single run; ablation matched on seed and densification."
    }
  ],
  "success_criteria_met": true,
  "failure_modes_checked": [
    {"name": "floaters", "detected": false, "evidence": "no large gaussians beyond scene bbox"},
    {"name": "train_test_gap", "detected": true, "evidence": "gap=4.3 dB > 3 dB threshold"}
  ]
}
```

This JSON is the analysis skill's primary input. Every hypothesis from the spec must produce a verdict. Every failure mode listed in the spec must be checked.

Metric implementation rules:

- PSNR / SSIM / LPIPS: compute per-view, then average. Save per-view values, not just aggregates — they reveal which views fail.
- LPIPS: state which backbone (VGG vs AlexNet) in the JSON.
- Chamfer / F-score: state the sampling density and threshold τ.
- For pose comparisons: align with similarity transform (umeyama) before computing ATE/RPE.
- For world models: if the spec specifies FVD, use a pinned I3D feature extractor and document the version.

Never hand-roll a metric where a canonical implementation exists. Cite the library or repo for each.

### Step 8: Wire up baselines

For every baseline in spec Section 6:

- If running it: create `configs/baselines/<name>.yaml` so `python run.py --config configs/baselines/<name>.yaml` reproduces it. The verification harness must run identically on all baselines for a fair comparison.
- If only citing paper numbers: add the cited number into `verify.py` as a constant with a clear comment naming the source paper and the eval protocol used by that paper. Flag this in the verification JSON so analysis can downgrade the comparison's confidence.

### Step 9: Smoke test before handoff

Run a short version (e.g., 200 iterations instead of 30k for GS; 1 epoch instead of full for a world model) on a small data subset to confirm:

- The training loop runs without errors
- `training_log.csv` is written and has the expected columns
- `render.py` produces at least one image
- `verify.py` runs to completion and produces a valid `verification.json` (verdicts may be "inconclusive" on the smoke run; that's fine)

If a smoke test fails, fix it before declaring the scaffold done. Do not hand off broken code with the rationale "the user will see the error and fix it."

If the environment cannot actually run the code (no GPU, missing data), write the code so it can be run elsewhere, and clearly state in the README that the smoke test was skipped and which command the user should run first.

### Step 10: Write the README

`README.md` includes:

- Install steps (with CUDA / OS caveats for the chosen framework)
- Data preparation command(s)
- Training command(s) for main config and each baseline
- Verification command
- Hardware required (matching spec Section 2 compute budget)
- Expected wallclock for each command on the target hardware
- Where outputs land

## Subdomain-specific notes

### GS-specific

- Use the spec's densification and pruning schedule verbatim. These are the most-tuned knobs in 3DGS and changing them silently invalidates comparisons.
- For Mip-Splatting: it's a drop-in change to the rasterizer's covariance computation. gsplat has it as a flag in recent versions.
- For 4D/dynamic: choose the parameterization (deformation MLP vs. per-gaussian trajectory) based on what the spec says. The two are not interchangeable.
- Always log final gaussian count — it's a leading indicator of overfit / memory pressure.

### RECON-specific

- For NeRF-family in nerfstudio, the framework owns the training loop. Wrap, don't reimplement.
- For neural SDF: Eikonal loss weight is critical. Use the paper's value; flag in spec hypotheses if you want to test alternatives.
- For pose-free: save the predicted poses to disk so the analysis skill can compare to a reference (e.g., COLMAP) if available.
- For LRM-family: state in the README that this is checkpoint inference and that retraining is out of scope.

### PHYS_AI-specific

- Start small. A 200M-param video model is large for a first iteration; if the spec asks for billion-param video models, push back during scaffolding and propose a smaller scale for first iteration.
- For action conditioning, the choice of conditioning mechanism (token concatenation, cross-attention, AdaLN) is itself a hypothesis. Make it a config flag, not a hardcoded design.
- For differentiable physics + rendering: separate the physics-step gradient and the rendering-step gradient in the loss accounting; mixing them hides which side is the bottleneck.
- For sim-to-real: include a "sim eval" and a "real eval" as separate verification entries; never aggregate.

## Anti-patterns

- **Reimplementing core framework components.** Use gsplat, nerfstudio, diffusers. The scaffold's job is wiring, not infrastructure.
- **Skipping the verification harness.** Without `verification.json`, the analysis skill cannot run.
- **Hand-rolling PSNR/SSIM/LPIPS.** Use canonical libraries (e.g., `lpips`, `torchmetrics`). State the version.
- **Aggregating metrics without saving per-view values.** Per-view values reveal which scenes fail.
- **Using `total_loss` as the only logged loss.** Always log every component separately.
- **Citing paper numbers as if they were measurements.** Mark them as cited and downgrade verdict confidence.
- **Pinning random framework versions.** If unsure, search for the current stable release; don't invent versions.
- **Silent CUDA / device mismatches.** If the target hardware can't run the chosen framework, say so in the README and refuse to scaffold until the spec is adjusted.
- **Generating code that doesn't smoke-test.** If it can't run 200 steps, it can't run 30k.

## Handoff

When scaffolding is complete and the smoke test passes (or is documented as deferred), tell the user:

> Code is at `cv_run/`. Run `python data/prepare.py` first, then `python run.py --config configs/main.yaml`. Verification with `python src/verify.py`. When training finishes, the `cv-analysis-report` skill reads `outputs/training_log.csv` and `outputs/verification.json`.

Do not invoke the analysis skill automatically — give the user time to train, look at intermediate renders, and decide whether the run was worth completing.
