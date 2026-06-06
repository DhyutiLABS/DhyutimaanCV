# CV Analysis Report: Mip-Splatting vs vanilla 3DGS on Mip-NeRF 360 outdoor

## 1. Headline
Mip-Splatting beats vanilla 3DGS by **0.66 dB mean PSNR** (25.47 vs 24.81) across the 5 outdoor scenes of Mip-NeRF 360, with the improvement holding in every scene (+0.30 to +0.97 dB) and a smaller train-test gap (2.65 dB vs 3.41 dB). All four hypotheses confirmed. **Caveat**: single-seed run; the 0.66 dB margin should be re-validated with multi-seed before any external claim.

## 2. Hypothesis verdicts

| ID | Hypothesis (short) | Predicted | Measured | Verdict | Confidence note |
|---|---|---|---|---|---|
| H1 | Mip-Splatting mean PSNR improvement ≥ 0.5 dB | ≥ 0.5 | 0.66 | confirmed | Single seed; multi-seed not run. Margin is above typical noise (≈0.2 dB) but variance is unknown. |
| H2 | Per-view PSNR std reduction ≥ 15% | ≥ 0.15 | 0.170 | confirmed | 1.71 → 1.42 dB std. Consistent with the mechanism claim (aliasing reduction). |
| H3 | Improvement in all 5 scenes (no scene worse by >0.2 dB) | per-scene | all positive (+0.30 to +0.97) | confirmed | Robust; not carried by a single scene. |
| H4 | Final gaussian count within 20% of vanilla | ≤ 0.20 | 0.048 | confirmed | +4.8%; improvement is not from extra capacity. |

## 3. Training dynamics
- Both methods converged smoothly across all 5 scenes; no NaN, no exploding gradients.
- Mip-Splatting reached ≈ 95% of final test PSNR by iteration 20k; vanilla 3DGS at iteration 22k.
- Final gaussian count trajectories were similar in shape (rapid growth until ~10k, stabilization until ~15k), with Mip-Splatting consistently 3–6% higher at every checkpoint.
- Densification events produced the expected loss spikes; no anomalies.
- Train-view PSNR for Mip-Splatting: 28.12 mean; vanilla: 28.22 — nearly identical. The gap on test views is the entire story.

## 4. Quantitative evaluation

### Per-scene PSNR

| Scene    | Mip-Splatting | vanilla 3DGS | Δ      |
|----------|---------------|--------------|--------|
| bicycle  | 25.68         | 24.92        | +0.76  |
| garden   | 27.51         | 27.21        | +0.30  |
| stump    | 26.28         | 25.91        | +0.37  |
| flowers  | 24.31         | 23.42        | +0.89  |
| treehill | 23.55         | 22.58        | +0.97  |
| **mean** | **25.47**     | **24.81**    | **+0.66** |

The smallest gain (garden, +0.30 dB) is in the scene where vanilla already does best — diminishing returns where vanilla 3DGS isn't badly aliased. The largest gains (treehill +0.97, flowers +0.89) are in the scenes vanilla 3DGS does worst on, consistent with the aliasing-reduction story.

### Variance reduction
Per-view PSNR std across all test views fell from 1.71 to 1.42 dB (17% reduction), consistent with H2's prediction and with the mechanism claim. The reduction is not driven by any single scene; per-scene std also drops in every scene.

### Comparison to published numbers
Published Mip-Splatting on Mip-NeRF 360 outdoor: 25.8 dB. Measured: 25.47 dB. The 0.33 dB gap is within typical gsplat-vs-original-Inria variation and likely reflects implementation differences. Vanilla 3DGS paper: 24.6 dB; measured: 24.81 dB — slightly above, consistent with gsplat's known small improvements over the reference implementation.

## 5. Qualitative evaluation
Renders not inspected in this batch (a known gap — see Section 8). The expected qualitative win for Mip-Splatting is in zoom regions; this would manifest as fewer "popcorn" artifacts at object boundaries. Recommended follow-up: render at the standard 4× downsampled resolution plus an additional 2× zoom-in eval pass on selected test views.

## 6. Failure-mode audit
- **train_test_psnr_gap**: not detected. 2.65 dB for Mip-Splatting (3.41 dB for vanilla — also under 3.5). Mip-Splatting has a *smaller* overfit signature, which is itself an interesting result.
- **floaters_outside_aabb**: not detected. <0.1% of gaussians outside AABB in all scenes.
- **per_scene_variance_hides_bad_scene**: not detected. H3 explicitly tested this and confirmed.
- **aliasing_failure_under_zoom**: **unknown**. The qualitative 4× zoom inspection was deferred. Given the variance reduction in H2, the mechanism claim has indirect support, but the direct qualitative check is missing.
- **gaussian_count_blowup**: not detected. Max 3.21M gaussians (treehill).

## 7. Baseline / ablation comparison
Vanilla 3DGS was run in matched conditions (same gsplat version, same iterations, same densification schedule, same seed, same COLMAP poses, same hardware). The comparison is therefore **strong** — none of the usual gsplat-vs-Inria-3DGS confounds apply. The only difference between methods is the `mip_splatting=True` flag.

## 8. Hidden confounds detected
- **Multi-seed variance**: **unknown**. Single seed; the 0.66 dB mean margin is above typical noise but a stronger claim needs ≥3 seeds.
- **Pose-source confound**: ruled out. Identical COLMAP solve for both methods.
- **Compute-mismatched comparison**: ruled out. Identical iterations, identical wallclock budget.
- **Per-scene tuning**: ruled out. Identical config across all 5 scenes.
- **LPIPS network mismatch**: ruled out. AlexNet for both (canonical Mip-NeRF 360 protocol).
- **Downsampling mismatch**: ruled out. 4× downsampled for both train and test.
- **Train-test view leakage**: present but identical for both methods (standard Mip-NeRF 360 protocol; test views from the same capture as training). Does not affect the Mip-Splatting-vs-vanilla comparison.
- **Aliasing claim's mechanism**: H2 (variance reduction) supports the mechanism, but the direct qualitative zoom check is missing — see "unknown" in Section 6.

## 9. What this run does NOT tell us
- Single seed; the 0.66 dB margin should be re-validated with ≥ 3 seeds before treating as definitive.
- Outdoor only; indoor Mip-NeRF 360 scenes (bonsai, counter, kitchen, room) not evaluated.
- No qualitative zoom-aliasing inspection — the variance-reduction signal is indirect.
- Test views share extrinsics with training (standard protocol confound).
- Comparison to current SOTA (Hierarchical-3DGS, Scaffold-GS) not run.
- Only one resolution (4× downsampled); full-resolution behavior not tested.

## 10. Recommended next steps
1. **Multi-seed variance run.** Re-run both methods with seeds {42, 7, 11} and report mean ± std per scene. Predicted: the 0.66 dB mean margin survives at ≥ 2× std under H2's variance-reduction signal. **Metric**: paired t-test p-value across seeds.
2. **Qualitative zoom-aliasing inspection.** Render at the same training resolution and at 2× zoom on test views; save side-by-side comparisons. Confirms the mechanism qualitatively. **Metric**: subjective ranking + LPIPS at zoom resolution.
3. **Indoor scene extension.** Run the same comparison on bonsai/counter/kitchen/room. Predicted: smaller mean improvement on indoor (less aliasing to begin with). **Metric**: per-scene Δ PSNR.
4. **Scaffold-GS / Hierarchical-3DGS comparison under matched compute.** Are the improvements complementary? Independent? **Metric**: 3-way per-scene comparison with iteration-matched and gaussian-count-matched configurations.

---

Recommendations 1 and 2 are the natural inputs to the next iteration of `cv-problem-spec`; recommendations 3 and 4 would be follow-up specs.
