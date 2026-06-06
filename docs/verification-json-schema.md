# `verification.json` schema reference (CV)

The `verification.json` file is the contract between `cv-scaffold` and `cv-analysis-report`. The scaffold's verification harness writes it; the analysis skill reads it. If a field is missing or malformed, the analysis skill marks the corresponding section as "inconclusive" rather than fabricating values.

This document is reference; the SKILL.md files are the source of truth for the conventions.

## Top-level shape

```json
{
  "spec_path": "problem-spec.md",
  "subdomain": "GS",
  "task": "novel_view_synthesis",
  "dataset": "mip_nerf_360",
  "split": "standard_1in8_holdout",
  "metrics_per_view":      [ ... ],
  "metrics_aggregate":     { ... },
  "diagnostics":           { ... },
  "hypothesis_verdicts":   [ ... ],
  "success_criteria_met":  true,
  "failure_modes_checked": [ ... ]
}
```

## Field-by-field

### `spec_path` (string, required)
Relative path to the `problem-spec.md` that defines the hypotheses being tested.

### `subdomain` (string, required)
One of `GS`, `RECON`, `PHYS_AI`, or a combination string like `GS+PHYS_AI`. Determines the failure-mode catalog the analysis skill walks through.

### `task` (string, required)
Canonical task name. Examples: `novel_view_synthesis`, `surface_reconstruction`, `mesh_extraction`, `monocular_dynamic_reconstruction`, `pose_estimation`, `video_world_model_rollout`.

### `dataset` and `split` (strings, required)
Identify the evaluation set. For standard benchmarks, use the canonical name (`mip_nerf_360`, `nerf_synthetic`, `tanks_and_temples`, `dtu`). For custom captures, use a stable user-chosen name; document the split in `data/splits/` so it can be re-derived.

### `metrics_per_view` (array of objects, required)

One object per evaluated view. Per-view values are mandatory — never collapse to aggregate without them. Reveals which views fail.

```json
{
  "view_id": "DSC00031",
  "psnr": 27.34,
  "ssim": 0.832,
  "lpips_vgg": 0.183
}
```

Field naming convention: metric name in lowercase, with the implementation variant suffixed (`lpips_vgg` vs `lpips_alex`). Other valid metrics per subdomain:

- **GS / RECON NVS**: `psnr`, `ssim`, `lpips_vgg`, `lpips_alex`, `flip`
- **Surface reconstruction**: `chamfer`, `f_score_tau_2mm`, `f_score_tau_5mm`, `normal_consistency`
- **Monocular depth**: `abs_rel`, `delta_1_25`, `delta_1_25_sq`
- **Pose**: `ate`, `rpe_trans`, `rpe_rot`
- **PHYS_AI world models**: `fvd_i3d`, `action_conditioned_mse`, `physics_probe_score`

### `metrics_aggregate` (object, required)

```json
{
  "psnr_mean": 27.21,
  "psnr_std":  0.84,
  "psnr_min":  25.40,
  "psnr_max":  29.10,
  "ssim_mean": 0.83,
  "lpips_vgg_mean": 0.186
}
```

Aggregates over `metrics_per_view`. Include at minimum mean, std, min, max for the primary metric.

### `diagnostics` (object, required)

Subdomain-specific health indicators. Examples:

- **GS**: `n_gaussians_final`, `render_fps_at_eval_resolution`, `train_view_psnr_mean`, `train_test_psnr_gap`
- **RECON**: `hash_grid_collision_rate`, `mean_ray_samples`, `sdf_eikonal_loss_final`
- **PHYS_AI**: `action_conditioning_gradient_norm`, `temporal_consistency_score`

`train_test_psnr_gap` is required for any NVS task — the analysis skill uses it as a primary overfit indicator.

### `hypothesis_verdicts` (array of objects, required)

One object per hypothesis in `problem-spec.md` Section 7.

```json
{
  "id": "H1",
  "statement": "Mip-Splatting reduces aliasing PSNR loss ...",
  "measured": 0.6,
  "threshold": 0.5,
  "direction": ">=",
  "verdict": "confirmed",
  "notes": "Single run; no seed variance estimated."
}
```

`verdict` is one of: `confirmed`, `refuted`, `inconclusive`. Margins within typical CV noise (PSNR < 0.2 dB, SSIM < 0.005, LPIPS < 0.005) without multi-seed evidence should be `inconclusive`.

### `success_criteria_met` (boolean, required)
True if all hypothesis verdicts are `confirmed` AND the aggregate metrics meet thresholds in spec Section 8.

### `failure_modes_checked` (array of objects, required)

One object per failure mode in `problem-spec.md` Section 9.

```json
{
  "name": "train_test_psnr_gap",
  "detected": true,
  "evidence": "gap=4.3 dB exceeds 3 dB threshold"
}
```

`detected` may be `true`, `false`, or the string `"unknown"` (with evidence explaining why it couldn't be checked).

## Schema validity check

Recommended: ship a `verify.py --schema-check` flag that reads `verification.json` and confirms required fields exist before saving. This catches incomplete runs before the analysis skill runs.
