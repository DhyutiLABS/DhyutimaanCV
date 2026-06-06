# CV subdomain taxonomy cheat sheet

A one-page reference for the three CV subdomains the DhyutimaanCV skills route across. Each skill's SKILL.md is the source of truth for behaviour; this doc summarizes the landscape so contributors can orient quickly.

## GS — 3D Gaussian Splatting

| Method family | Representative methods | When to use |
|---|---|---|
| Vanilla 3DGS | Kerbl et al. 2023 | Baseline. Most reproducible result; lots of follow-up. |
| Anti-aliasing | Mip-Splatting, Scaffold-GS, Hierarchical-3DGS | Multi-resolution captures, zoom robustness. |
| Surface-aligned | 2DGS, SuGaR, GaussianSurfels | Mesh extraction; geometry is the deliverable. |
| Dynamic / 4D | 4DGS, Deformable-GS, Dynamic 3D Gaussians | Time-varying scenes; monocular video. |
| Sparse-view | FSGS, SparseGS, DNGaussian | Few-view captures (≤10 images). |
| Large scale | VastGaussian, Hierarchical-3DGS, Octree-GS | Outdoor / city-scale. |
| Semantic | LangSplat, Feature-3DGS, OpenGaussian | Language queries, segmentation. |
| Relightable | Relightable3DGS, GS-IR | Inverse rendering; novel lighting. |
| Generation | DreamGaussian, GaussianDreamer, LGM | Text → 3D / image → 3D. |

**Canonical benchmarks**: Mip-NeRF 360 (indoor/outdoor), Tanks and Temples (Train/Truck/Playground), Deep Blending, NeRF Synthetic.

**Canonical metrics**: PSNR / SSIM / LPIPS for NVS; Chamfer / F-score for surface-aligned.

**Canonical framework**: `gsplat` (Nerfstudio) as default; original Inria 3DGS for reproduction of older numbers.

## RECON — 3D scene reconstruction from 2D images

| Method family | Representative methods | When to use |
|---|---|---|
| NeRF baselines | NeRF, Mip-NeRF, Instant-NGP, Mip-NeRF 360, Zip-NeRF | Implicit field NVS; well-studied. |
| Grid / factorized | TensoRF, K-Planes, Plenoxels | Fast training; explicit memory. |
| Neural SDFs | NeuS, VolSDF, Neuralangelo, BakedSDF | Geometry is the deliverable. |
| Classical SfM/MVS | COLMAP, Glomap, PatchMatchStereo, OpenMVS | Need pose + dense depth; well-validated. |
| Generalizable | PixelNeRF, IBRNet, ENeRF, MVSNeRF | Test-time inference without per-scene training. |
| Pose-free | DUSt3R, MASt3R, VGGT, ACE-Zero, BARF | No COLMAP available; in-the-wild captures. |
| Object-level feed-forward | LRM, TripoSR, InstantMesh, MeshLRM, GS-LRM | Single image → 3D object. |

**Canonical benchmarks**: NeRF Synthetic, Mip-NeRF 360, Tanks and Temples, DTU, ETH3D, BlendedMVS, ScanNet++.

**Canonical metrics**: PSNR/SSIM/LPIPS (NVS), Chamfer + F-score @ τ (surface), AbsRel + δ<1.25 (depth), ATE/RPE (pose).

**Canonical frameworks**: `nerfstudio` (NeRF-family), official `neus`/`neuralangelo` (SDF), `colmap`/`glomap` (SfM), `dust3r`/`mast3r`/`vggt` checkpoints (pose-free).

## PHYS_AI — Physical AI / world models

| Method family | Representative methods | When to use |
|---|---|---|
| Video diffusion as simulator | Sora, Cosmos, Lumiere, Genie, Genie 2 | Action-conditioned video prediction at scale. |
| Differentiable physics + rendering | PhysGaussian, Spring-Gaus, DiffTaichi, Brax | Physics-grounded reconstruction; control. |
| Sim-to-real for vision policies | Domain randomization, learned features | Embodied agents from sim training. |
| Embodied + neural scene priors | Habitat-Sim + NeRF, GR00T | Long-horizon navigation / manipulation. |
| World models with explicit dynamics | Dreamer line, JEPA, V-JEPA | Latent dynamics for control. |

**Canonical benchmarks**: Habitat, ProcTHOR, RoboCasa, Open X-Embodiment (OXE), DROID, Isaac Lab. For video models, FVD on Kinetics / UCF101 plus action-conditioned metrics on a target domain.

**Canonical metrics**: FVD (with pinned I3D extractor), action-conditioned MSE, physics-probe scores, downstream task success rate.

**Canonical frameworks**: `diffusers` + small DiT for video models; `mitsuba 3` + `gsplat` for differentiable physics + rendering; `brax` / `mujoco-mjx` / `difftaichi` for differentiable physics; `habitat-sim` / `isaac-lab` for embodied data.

## When subdomains overlap

A request can span two subdomains. Common combinations:

- **GS + PHYS_AI**: physics-grounded gaussian splatting (PhysGaussian-style). Spec inherits failure modes from both: appearance/geometry tradeoff (GS), physical-constraint violation (PHYS_AI).
- **RECON + PHYS_AI**: physics-augmented NeRF or neural SDF (e.g., for dynamics-aware reconstruction). Same.
- **GS + RECON**: comparing 3DGS to NeRF as NVS methods. Common.

When the spec spans two, set `subdomain` in `verification.json` as `"GS+PHYS_AI"` etc., and ensure failure-mode checks run from both catalogs.
