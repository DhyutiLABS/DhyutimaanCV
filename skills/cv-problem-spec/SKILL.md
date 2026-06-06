---
name: cv-problem-spec
description: Turn an informal computer vision research request into a structured, falsifiable problem specification that downstream scaffolding and analysis agents act on. Use whenever the user wants to set up a CV experiment in 3D Gaussian Splatting (3DGS, 2DGS, 4DGS, Mip-Splatting, dynamic GS, language or feature GS, relightable GS), 3D scene reconstruction from 2D images (NeRF, Instant-NGP, Mip-NeRF 360, Zip-NeRF, neural SDFs, MVS, SfM, DUSt3R, MASt3R, VGGT, LRM-family feed-forward 3D), or Physical AI and world models (video-diffusion-as-simulator, differentiable physics, sim-to-real, embodied vision, physics-grounded reconstruction). Also trigger when the user asks to frame, specify, draft, scope, or set up a CV experiment; hands over cv-knowledge-base.md and asks what to try; says things like "I want to do gaussian splatting on my own scene" or "let's beat Zip-NeRF on Mip-NeRF 360"; or asks for hypotheses, ablations, or a problem statement for a CV or 3D study. Outputs problem-spec.md that cv-scaffold consumes.
---

# CV Problem Spec

This skill turns a fuzzy "I want to do X in 3D vision" request into a concrete, machine-readable problem spec. The spec is the contract: every downstream agent (scaffolding, training, analysis) reads it and acts on its fields. Vague specs produce vague code and useless analyses, so the work here is to *force* precision early — even at the cost of asking clarifying questions or stating assumptions explicitly.

CV problems are dominated by data, baselines, and evaluation protocol. A spec that doesn't pin these down is worth very little, because the difference between "great result" and "bad result" usually lives there, not in the method itself.

## When to use this skill

Trigger when:

- The user wants to set up a CV experiment, even casually ("let's try gaussian splatting on a phone capture")
- The user has `cv-knowledge-base.md` notes and asks what to try next
- The user is unclear on a CV setup and wants help framing it
- A previous spec needs revision (new scene, new dataset, new baseline)

Do *not* trigger for pure literature questions (use `literature-survey-cv`), pure implementation on an already-specified problem (use `cv-scaffold`), or analysis of completed runs (use `cv-analysis-report`).

## Subdomain routing

Identify the subdomain up front, because reference data, default architecture, and failure modes differ:

- **GS** — 3D Gaussian Splatting and variants
- **RECON** — 3D scene reconstruction from 2D images (NeRF / neural SDF / MVS / SfM / feed-forward)
- **PHYS_AI** — physical AI, world models, embodied vision, physics-grounded reconstruction

If the problem spans two (e.g., "physics-grounded 4D gaussians"), state both and inherit defaults from each.

## Output: the problem spec document

Always produce a single markdown file named `problem-spec.md` with the following section structure. Downstream skills parse these headers — do not rename or reorder them.

```markdown
# CV Problem Spec: <short name>

## 0. Subdomain
One of: GS, RECON, PHYS_AI, or a combination. Set the dominant one first.

## 1. Problem statement
One paragraph in plain language. What are we trying to do and why. Mention the input modality (single image, posed multi-view, monocular video, unposed images, RGB-D, simulated scenes, …) and the desired output (novel view synthesis, mesh, SDF, gaussian set, video prediction, control policy, …).

## 2. Task and evaluation protocol
- **Task**: NVS, mesh extraction, dynamic reconstruction, monocular depth, video generation, embodied policy, …
- **Dataset(s)**: name, version, split, license. For custom captures: number of frames, capture device, pose source (COLMAP / DUSt3R / known / IMU+SLAM / none).
- **Train / val / test split**: cite the protocol if standard (e.g., "Mip-NeRF 360 standard 1-in-8 holdout"); fully define it if custom.
- **Metrics**: list each, with the exact computation. E.g.:
  - PSNR / SSIM / LPIPS (which LPIPS net: VGG or AlexNet?)
  - Chamfer / F-score @ τ (state τ)
  - Depth: AbsRel, δ<1.25
  - For world models: FVD, action-conditioned consistency, downstream task success rate
- **Compute budget**: GPU type, VRAM, max training hours.

## 3. Inputs and representation
- Representation: 3D gaussians / MLP+hash / SDF / tri-plane / mesh / video tokens / latent dynamics / ...
- Input format and preprocessing pipeline (with pose source if applicable)
- Resolution(s) at train and at eval
- Any background / mask handling

## 4. Reference / ground truth
How we will know the method is right. One of:
- A held-out test set with ground-truth images (NVS)
- Ground-truth mesh or depth (DTU, ScanNet)
- Action-conditioned simulator ground truth (for world models)
- Real-world rollout success (for embodied policies)
- Synthetic ground truth from a controlled scene
- None available (flag this — limits what analysis can conclude)

State explicitly whether the test views came from the same capture as training, and whether the pose for test views came from the same SfM solve (a common confound).

## 5. Architecture, training, and inference plan
- Method family and base implementation (e.g., "gsplat 1.x with default densification, 30k iters")
- Backbone / network choices (Fourier features, hash grid resolution, SH degree, MLP depth/width, transformer layers, deformation MLP, etc.)
- Loss terms and weights (RGB L1 / L2, SSIM, depth supervision, regularization, opacity, scale)
- Optimizer schedule (Adam, learning rates per parameter group, schedule, total iterations)
- Densification / pruning schedule (for GS) or sampling strategy (for NeRF)
- Test-time inference plan (render size, batch size)
- Hardware target

## 6. Baselines
Mandatory section. CV results are meaningless without baselines. List:
- At least one strong baseline from the literature with a known number on the chosen benchmark
- The implementation used for the baseline (official code, re-implementation, or paper-reported number — flag which)
- Whether the baseline is being re-run in matched conditions or just cited

If no baseline is being run, state why and flag this as a major limitation.

## 7. Hypotheses (falsifiable)
2–4 hypotheses, each phrased so it can be confirmed or refuted by a specific measurement.

Bad: "our method will look good."
Good: "Adding 3D smoothing (Mip-Splatting style) reduces aliasing PSNR loss at 4× downsampled eval on Mip-NeRF 360 by at least 0.5 dB relative to vanilla 3DGS, at less than 10% extra training time."

Each hypothesis must specify:
- The intervention or comparison
- The metric
- The threshold or direction
- The benchmark / split

## 8. Success criteria
Specific numbers grounded in the literature's current SOTA. E.g.:
- "PSNR ≥ 27.5 on Mip-NeRF 360 outdoor scenes (matching or beating 3DGS baseline)"
- "Chamfer < 0.5 mm on DTU object-level reconstruction (within 10% of Neuralangelo)"
- "Action-conditioned FVD on Habitat rollouts ≤ X"

If you don't know the literature SOTA, say so and consult `cv-knowledge-base.md` before finalizing.

## 9. Known failure modes to watch for
Subdomain-specific. The analysis skill checks these explicitly.

**GS**: floaters, popcorn artifacts, view-dependent flicker, gaussian count blow-up, opacity collapse, geometry-vs-appearance trade, train-view PSNR vs test-view PSNR gap, anti-aliasing failure at zoom.

**RECON**: NeRF cloudiness, sharp edges blurred, background bleeding into foreground, semi-transparent floaters, depth degeneracy in textureless regions, pose error confounding (especially for sparse/in-the-wild captures), 1-in-8 holdout being too easy.

**PHYS_AI**: physical constraint violation, energy non-conservation, hallucinated dynamics in regions unseen by the conditioning, action-frame misalignment, sim-to-real domain gap, reward hacking, distribution shift between training and rollout.

## 10. Out of scope
What we are explicitly NOT doing in this iteration. Keeps follow-on questions grounded.
```

## Workflow

Follow these steps in order. Do not skip ahead.

### Step 1: Establish the problem

Read the conversation and any `cv-knowledge-base.md`. If any of the following are missing, ask in a single batched question:

- The subdomain (GS / RECON / PHYS_AI)
- The dataset or input source (and how poses will be obtained if needed)
- The target task (NVS, mesh, dynamic recon, video prediction, …)
- The metric(s) the user cares about
- The compute they have available

If the user is exploring and doesn't know yet, suggest 2–3 canonical starting points with their tradeoffs:

**GS suggestions**
- *Static scene, posed images, NVS on Mip-NeRF 360 garden scene*: fastest to ship, well-trodden, easy to beat baseline.
- *Phone capture (your own scene) with COLMAP poses, vanilla 3DGS*: hands-on, shows the full pipeline.
- *4D / monocular dynamic on a short clip from DyCheck or NeRF-DS*: harder, but engages the time dimension.

**RECON suggestions**
- *2D image set → 3D mesh with neural SDF (NeuS on DTU object)*: clean ground truth, controlled comparison.
- *NeRF on NeRF Synthetic (Lego, Drums, ...)*: still the most reproducible NVS benchmark.
- *Unposed image set → 3D with DUSt3R/MASt3R or VGGT*: pose-free is a strong recent trend; good for "in the wild."

**PHYS_AI suggestions**
- *Action-conditioned video prediction on a small simulated environment (e.g., a MuJoCo Cartpole or Habitat rollout)*: small enough to actually train.
- *Physics-grounded 3DGS (PhysGaussian replication on a single object)*: bridges GS and physics.
- *Sim-to-real depth or segmentation transfer with a tiny benchmark*: tests the gap directly.

### Step 2: Lock the evaluation protocol

This is the most consequential step in CV. Without a pinned-down protocol, the analysis skill cannot tell success from artifact. Specify:

- Exact dataset and split (cite the canonical protocol if one exists)
- Pose source for test views, and whether it differs from training
- Exact metric implementations (which LPIPS network, which downsampling, what masks)
- Whether numbers will be reported on the standard scenes or a subset (and if a subset, why)

If the user doesn't know, propose the standard protocol from the most recent SOTA paper on that benchmark.

### Step 3: Pin baselines

A CV experiment without a fair baseline is not an experiment. Require at least one baseline. Prefer running the baseline yourself in matched conditions over citing paper-reported numbers (which can be evaluated on different splits, different pose sources, different metric implementations).

If you'll cite paper numbers, mark this clearly in Section 6 — it limits hypothesis verdicts to "consistent with" rather than "outperforms."

### Step 4: Propose architecture and training plan

Default starting points (the user can override). All defaults are conservative — designed to actually train end-to-end on a single GPU.

**GS defaults**
- gsplat or original 3DGS code, 30k iterations, default densification schedule (start at 500, stop at 15k), opacity reset at 3k.
- SH degree 3, max gaussians ~3M for outdoor / ~1M for indoor.
- Loss: 0.8 × L1 + 0.2 × SSIM.
- Adam with default per-parameter learning rates from the original paper.
- Hardware: single A100/3090; 24 GB minimum for outdoor.

**RECON defaults**
- For NeRF-family: Nerfstudio's `nerfacto` or Instant-NGP; 20k–30k iterations; hash grid resolution L=16, T=2^19.
- For neural SDF: NeuS or Neuralangelo defaults; flag that Neuralangelo needs more compute.
- For pose-free: DUSt3R / MASt3R checkpoint inference, no training; or VGGT inference.
- Hardware: 12–24 GB GPU for most NeRF variants.

**PHYS_AI defaults**
- For video world models: a small (≤500M param) DiT / U-ViT, short clip length (4–16 frames), low resolution (64–128 px) for first iteration.
- For differentiable physics + rendering: Mitsuba 3 or DiffTaichi for the physics, gsplat for the renderer; budget ≤8 hours per run.
- Hardware: state the GPU and memory required; world model training is the most compute-hungry of the three subdomains.

Treat all loss weights as hypotheses, not as fixed values; surface them in Section 7 for examination.

### Step 5: Draft falsifiable hypotheses

Push back hard on vague hypotheses. Each must specify intervention, metric, threshold/direction, benchmark.

Well-formed examples:

- "Mip-Splatting reduces PSNR drop under 4× downsampling on Mip-NeRF 360 outdoor by at least 0.5 dB compared to vanilla 3DGS, with <10% training-time overhead."
- "MASt3R-derived poses produce vanilla-3DGS reconstructions within 1.0 PSNR of COLMAP poses on Tanks and Temples Train/Truck, removing the COLMAP step."
- "A 200M-parameter DiT trained on Habitat rollouts achieves action-conditioned FVD below X within 24 GPU-hours."

Needs rewriting:

- "Our method will look better" → no metric.
- "Gaussian splats are faster than NeRF" → well-known; not a hypothesis worth testing.
- "We will beat the state of the art" → on what split? by how much?

### Step 6: Specify known failure modes

Subdomain-specific defaults (above) plus any that come up in `cv-knowledge-base.md`. The analysis skill walks through this list and reports for each whether it occurred.

### Step 7: Write the spec and confirm

Write `problem-spec.md` to the working directory. Summarize for the user in 5–7 lines covering: subdomain, dataset and evaluation protocol, baselines, headline hypothesis, success threshold. Ask if anything should change before scaffolding begins.

## Worked examples

**Example 1: GS on a personal scene**

User says: *"I shot 80 photos of my living room and want to make a gaussian splat."*

The skill should:

1. Subdomain: GS. Pose source: COLMAP (default) or DUSt3R/MASt3R (pose-free; faster if photos are of an unfamiliar scene with weak features).
2. Task: NVS with a 1-in-8 holdout for quantitative eval; full set for qualitative.
3. Default config: gsplat, 30k iters, SH=3, default densification.
4. Baseline: vanilla 3DGS reference implementation on the same poses.
5. Headline hypothesis: "Mip-Splatting reduces test-view PSNR variance across the 10 holdout views by at least 25% compared to vanilla 3DGS on this scene."
6. Failure modes: floaters in the ceiling, view-dependent flicker on glossy surfaces, train-vs-test PSNR gap > 2 dB.
7. Out of scope: relighting, mesh extraction, editing.

**Example 2: pose-free 3D reconstruction**

User says: *"I want to test whether VGGT poses are good enough to drop COLMAP."*

The skill should:

1. Subdomain: RECON.
2. Task: NVS on Tanks and Temples Train scene; both pose sources compared with the same downstream NeRF (nerfacto).
3. Evaluation: standard T&T split, PSNR/SSIM/LPIPS, plus pose error vs. COLMAP as a reference (Absolute Trajectory Error).
4. Baselines: nerfacto with COLMAP poses; nerfacto with VGGT poses.
5. Hypotheses: "VGGT poses yield nerfacto PSNR within 0.5 dB of COLMAP poses on T&T Train, while reducing preprocessing wallclock by 5×."
6. Failure modes: pose drift causing 3D structure misalignment; scale ambiguity affecting depth metrics.

**Example 3: a tiny world-model experiment**

User says: *"I want to see if I can train a video model that obeys gravity on a Habitat scene."*

The skill should:

1. Subdomain: PHYS_AI.
2. Task: action-conditioned video prediction; metric = action-following accuracy + a physics consistency probe (object trajectories under gravity match simulator).
3. Dataset: 10k Habitat rollouts at 64×64, 16-frame clips.
4. Default config: 200M-param DiT, 100k iterations, ≤24 GPU-hours.
5. Baselines: action-conditioned video diffusion paper's reported number on a similar setup, plus a no-action ablation.
6. Hypotheses: "Conditioning on action tokens reduces trajectory MSE by ≥30% over a no-action baseline."
7. Failure modes: hallucinated dynamics in occluded regions; action-frame misalignment; mode collapse to averaged motion.

## Anti-patterns

- **Specifying without baselines.** A CV result without a baseline is not a result.
- **Specifying without a pinned evaluation protocol.** Splits, pose sources, metric implementations all differ across the literature; if you don't pin them, you cannot make a credible comparison.
- **Over-specifying architecture before the problem is clear.** Architecture is a hypothesis, not a given.
- **Writing hypotheses that can't fail.** "Our method works" is not a hypothesis.
- **Treating loss weights or densification schedules as fixed.** They are tunable knobs; flag them for examination in analysis.
- **Mixing literature review into the spec.** That belongs in the knowledge base; the spec is operational.
- **Underspecifying input modality.** "Some images" is not a spec. Posed? Unposed? Monocular video? RGB-D? It matters.
- **Hiding train-vs-test view leakage.** If test views share extrinsics or scene-specific tuning with training, say so.

## Handoff

When the spec is written and confirmed, tell the user: "Spec is at `problem-spec.md`. Ready for the `cv-scaffold` skill, which will generate the PyTorch code from this." Do not invoke the next skill automatically — give the user a chance to refine.
