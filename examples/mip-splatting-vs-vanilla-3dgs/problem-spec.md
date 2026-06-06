# CV Problem Spec: Mip-Splatting vs vanilla 3DGS on Mip-NeRF 360 outdoor

## 0. Subdomain
GS

## 1. Problem statement
Vanilla 3DGS (Kerbl et al. 2023) is the current default for explicit-3D NVS but is known to alias under zoom and downsampling. Mip-Splatting (Yu et al. 2024) modifies the rasterizer's 2D screen-space and 3D world-space filters to suppress aliasing. We test whether this anti-aliasing translates to measurable PSNR/SSIM improvement on the outdoor scenes of Mip-NeRF 360 under matched compute and matched COLMAP poses, and whether the improvement is robust across the seven outdoor scenes rather than carried by one or two.

## 2. Task and evaluation protocol
- **Task**: novel view synthesis (NVS)
- **Dataset**: Mip-NeRF 360 (Barron et al. 2022), outdoor scenes only — bicycle, garden, stump, flowers, treehill (5 scenes; we exclude treehill if pose recovery fails)
- **Train / val / test split**: standard Mip-NeRF 360 1-in-8 holdout
- **Image resolution**: 4× downsampled images (canonical), eval at the same resolution as training
- **Pose source**: COLMAP, identical for both methods (no per-method re-solve)
- **Metrics**:
  - PSNR (per-view, then averaged)
  - SSIM (skimage, gaussian weights, full-image)
  - LPIPS (AlexNet backbone, canonical for Mip-NeRF 360 reporting)
- **Compute budget**: 1× A100 40GB, 30k iterations per scene, ~45 minutes per scene → ~8 hours total across both methods and 5 scenes.

## 3. Inputs and representation
- 3D gaussian primitives with SH degree 3 and learned opacity, position, covariance
- Mip-Splatting variant uses 3D smoothing kernel (default σ_3d) and modified 2D filter
- Image input resolution: 4× downsampled (canonical for Mip-NeRF 360)

## 4. Reference / ground truth
- Held-out 1-in-8 test views from the same capture as training
- Caveat: standard protocol; test views share scene-specific COLMAP solve with training (a known confound but matches all published results)

## 5. Architecture, training, and inference plan
- Framework: `gsplat` 1.x (default for both methods); Mip-Splatting enabled via `mip_splatting=True` flag
- Iterations: 30,000
- Densification: gsplat default — start at 500, stop at 15,000, opacity reset at 3,000
- Loss: 0.8 × L1 + 0.2 × SSIM
- Optimizer: Adam with default per-parameter learning rates from the original 3DGS paper
- Random seed: 42 (single seed for v1; multi-seed in follow-up)
- Render resolution: same as training (4× downsampled)

## 6. Baselines
- **Vanilla 3DGS via gsplat**: matched configuration, only difference is `mip_splatting=False`. Run in matched conditions. Source: gsplat 1.x. Status: re-run, not paper-cited.
- (Cited only for context) Reported Mip-Splatting PSNR on Mip-NeRF 360 outdoor: 25.8 dB mean (Yu et al. 2024 paper); reported vanilla 3DGS PSNR: 24.6 dB. Note these may have used different COLMAP versions and downsampling.

## 7. Hypotheses (falsifiable)
- **H1**: Mip-Splatting improves mean PSNR across the 5 outdoor scenes by ≥ 0.5 dB compared to vanilla 3DGS under identical training compute (30k iterations) and identical COLMAP poses.
- **H2**: Mip-Splatting reduces per-view PSNR standard deviation across all evaluation views by ≥ 15% compared to vanilla 3DGS (the aliasing-reduction claim should also reduce variance, not just shift the mean).
- **H3**: The PSNR improvement holds in *all* 5 individual scenes — no scene where Mip-Splatting underperforms vanilla by more than 0.2 dB. (Tests against the result being carried by 1-2 favorable scenes.)
- **H4**: Final gaussian count for Mip-Splatting is within 20% of vanilla 3DGS. (Tests that the improvement isn't from spending more gaussians.)

## 8. Success criteria
- Mean PSNR (Mip-Splatting) ≥ 25.5 dB on outdoor scenes; should be at or above vanilla 3DGS's gsplat-replicated number.
- Improvement direction confirmed for all 5 scenes individually.
- Train-test PSNR gap not blown out (< 3 dB) — overfit shouldn't be the explanation.

## 9. Known failure modes to watch for
- **Train-test PSNR gap > 3 dB**: overfit, would invalidate any improvement claim.
- **Floaters near scene AABB**: gaussians outside scene bounds; check final.
- **Per-scene variance hides bad scene**: H3 explicitly tests this.
- **Aliasing failure case**: visual artifacts under 4× zoom on rendered novel views (qualitative check).
- **Gaussian count blow-up**: > 5M gaussians by end of training would indicate densification runaway.

## 10. Out of scope
- Indoor scenes (separate experiment)
- Mip-NeRF 360 at full resolution (only canonical 4× downsampled)
- Multi-seed variance estimation (single seed for v1; flagged as a follow-up)
- Comparison to Zip-NeRF or other NeRF-family methods (separate spec)
- Mesh extraction or downstream geometric tasks
