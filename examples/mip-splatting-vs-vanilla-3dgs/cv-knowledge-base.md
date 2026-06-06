# CV Literature Survey: Mip-Splatting and 3DGS anti-aliasing on Mip-NeRF 360

## Scope
Survey conducted June 2026. Focused on anti-aliasing variants of 3D Gaussian Splatting evaluated on Mip-NeRF 360 outdoor scenes. Subdomain: GS. Out of scope: dynamic / 4D, sparse-view, generation.

## Headline findings
- Vanilla 3DGS (Kerbl et al. 2023) is the field-standard baseline. Reported Mip-NeRF 360 outdoor PSNR ≈ 24.6 dB at 4× downsampled resolution; the gsplat re-implementation tends to match within 0.3 dB.
- Mip-Splatting (Yu et al. 2024) reports ≈ 25.8 dB on the same protocol, attributing the gain to a 3D smoothing kernel + 2D screen-space filter that suppresses aliasing under zoom.
- Scaffold-GS (Lu et al. 2024) and Hierarchical-3DGS (Kerbl et al. 2024) report comparable or slightly better numbers but use larger compute budgets and structural changes (anchor-based, multi-level).
- Aliasing reduction is the main contested claim — papers disagree on whether the gain shows up uniformly across scenes or is carried by a few favorable cases. None of the papers report per-scene variance reduction explicitly.
- All publicly-replicable methods on Mip-NeRF 360 use COLMAP poses identical to the published evaluation protocol; differences in COLMAP version can shift numbers by ≈ 0.2 dB.

## Taxonomy of relevant work

### Vanilla 3DGS baseline
- **Kerbl et al. 2023 (SIGGRAPH)**: original 3DGS. [code, github.com/graphdeco-inria/gaussian-splatting, ★13k, active]
- gsplat re-implementation by Nerfstudio: actively maintained, supports Mip-Splatting and Scaffold-GS as flags.

### Anti-aliasing variants
- **Mip-Splatting (Yu et al. 2024, CVPR)**: 3D smoothing kernel + 2D screen-space filter. [code, github.com/autonomousvision/mip-splatting, ★800+]. Headline number: 25.8 dB on MipNeRF 360 outdoor at 4× downsampled. Limitations: paper does not report per-scene variance.
- **Scaffold-GS (Lu et al. 2024, CVPR)**: anchor-based, indirectly addresses aliasing via local feature LoD. Stronger but more compute.
- **Hierarchical-3DGS (Kerbl et al. 2024, SIGGRAPH Asia)**: multi-LoD; expensive.

### Surface-aligned (related but different goal)
- 2DGS, SuGaR — solve geometry, not appearance aliasing; mentioned for completeness.

## Findings by benchmark: Mip-NeRF 360 outdoor at 4× downsampled

Current public numbers (PSNR, mean across 5 outdoor scenes):
- Vanilla 3DGS (paper): 24.6
- Vanilla 3DGS (gsplat re-implementation): typically 24.7–25.0
- Mip-Splatting (paper): 25.8
- Scaffold-GS (paper): 26.0 (with substantially more compute)

Per-scene SOTA breakdowns are reported in supplementary tables for most papers but not always in main text. Per-view variance is reported by none.

## Common failure modes documented in the literature
- **Aliasing under zoom**: documented by Mip-Splatting (Yu 2024) — vanilla 3DGS produces popcorn artifacts at 4× downsampled rendering.
- **Floaters in outdoor scenes**: documented across multiple 3DGS papers; partially mitigated by SH degree clamping and opacity reset schedules.
- **Per-scene variance**: not formally documented; anecdotal reports on github issues that some outdoor scenes (treehill, flowers) underperform consistently.
- **Compute mismatch in comparisons**: a recurring concern — Hierarchical-3DGS uses >2× the iterations of vanilla 3DGS; direct PSNR comparisons are not strictly matched.

## Implementation landscape
- gsplat (Nerfstudio): cleanest default. Supports `mip_splatting=True` as a runtime flag.
- Inria 3DGS (graphdeco-inria/gaussian-splatting): reference; older API; harder to swap variants.
- Brush (Rust): fast but limited extensibility.

## Open problems and contested points
- Whether the Mip-Splatting improvement holds uniformly across outdoor scenes or is carried by a subset. The paper's aggregate-only reporting can't distinguish these.
- Whether PSNR alone captures the aliasing-reduction benefit. LPIPS and SSIM may be more sensitive to the perceptual aliasing artifacts.
- Whether the improvement is achieved by Mip-Splatting actually suppressing aliasing or by it spending more gaussians (densification differences).

## Recommended starting points for problem-spec
1. **Mip-Splatting vs vanilla 3DGS on Mip-NeRF 360 outdoor, gsplat for both, matched config**. Easy to run; tests the headline claim under matched conditions. Worth running per-scene to address the per-scene-variance open question. Cite gsplat as the implementation. Expected mean delta: ~0.5–1.0 dB based on published numbers.

2. **Mip-Splatting variance across scenes**: instead of just mean PSNR, report per-view standard deviation. If aliasing is being reduced, variance should also drop. Tests the mechanism claim, not just the aggregate.

3. **Gaussian-count-matched comparison**: explicitly control for final gaussian count between methods. If Mip-Splatting only wins by spending more gaussians, that should be visible.

## Sources
1. Kerbl, B., Kopanas, G., Leimkühler, T., Drettakis, G. *3D Gaussian Splatting for Real-Time Radiance Field Rendering*. SIGGRAPH 2023. arXiv:2308.04079. [code, github.com/graphdeco-inria/gaussian-splatting, ★13k, active]
2. Yu, Z., Chen, A., Huang, B., Sattler, T., Geiger, A. *Mip-Splatting: Alias-free 3D Gaussian Splatting*. CVPR 2024. arXiv:2311.16493. [code, github.com/autonomousvision/mip-splatting, ★800+, active]
3. Lu, T., et al. *Scaffold-GS: Structured 3D Gaussians for View-Adaptive Rendering*. CVPR 2024. arXiv:2312.00109. [code, active]
4. Kerbl, B., et al. *A Hierarchical 3D Gaussian Representation for Real-Time Rendering of Very Large Datasets*. SIGGRAPH Asia 2024.
5. Barron, J. T., et al. *Mip-NeRF 360: Unbounded Anti-Aliased Neural Radiance Fields*. CVPR 2022. arXiv:2111.12077.
6. Nerfstudio team, *gsplat*. [github.com/nerfstudio-project/gsplat, ★2k, active]
