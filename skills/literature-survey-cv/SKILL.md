---
name: literature-survey-cv
description: Conduct focused literature surveys on computer vision research, especially 3D Gaussian Splatting (3DGS, 2DGS, 4DGS, Mip-Splatting, Scaffold-GS, SuGaR, language-embedded GS, relightable GS), 3D scene reconstruction from 2D images (NeRF, Instant-NGP, Mip-NeRF 360, Zip-NeRF, TensoRF, neural SDFs like NeuS and VolSDF, MVS, SfM, COLMAP, Glomap, DUSt3R, MASt3R, VGGT, feed-forward LRM, TripoSR, InstantMesh), and Physical AI or world models (video-as-simulator like Sora, Cosmos, Genie; differentiable physics; embodied vision; sim-to-real; physics-grounded reconstruction like PhysGaussian). Trigger when the user asks for a literature survey, lit review, state of the art, recent work, or what has been tried; uploads CV papers for synthesis; mentions a benchmark (Mip-NeRF 360, Tanks and Temples, ScanNet, DTU, Objaverse, OXE, Habitat) for context; or asks about failure modes in 3D reconstruction or world modeling. Produces a markdown knowledge base that cv-problem-spec consumes.
---

# CV Literature Survey

This skill conducts a focused, structured literature survey on computer vision research and emits a knowledge base in a format the `cv-problem-spec` skill directly consumes. The output is *operational*, not encyclopedic — the question this survey answers is always "what does this tell us to try next?", not "everything ever published in CVPR."

CV moves fast and is GitHub-driven. A survey that ignores code releases, project pages, and the actual benchmarks people report on will mislead the user. Treat code availability and concurrent work on arXiv as first-class evidence.

## When to use this skill

Trigger when the user:

- Asks for a literature survey, review, or summary in 3D reconstruction, novel view synthesis, gaussian splatting, NeRF, MVS/SfM, neural rendering, world models, or physical AI
- Mentions a specific method or benchmark and asks "what's been done?" or "what beats this?"
- Uploads CV papers and asks for synthesis
- Asks about a failure mode ("why do gaussians produce floaters?", "why does NeRF blur at edges?") and wants references
- Is preparing to write a problem spec and needs grounding in prior work

Do *not* trigger for pure implementation questions on an already-chosen method, analysis of completed runs, or generic ML literature unconnected to vision/3D/embodied work.

## Subdomain routing

The user's question almost always falls into one of three subdomains. Identify which (or which combination) up front, because the taxonomy, sources, and "what to try" recommendations differ.

- **3D Gaussian Splatting (3DGS family)** — explicit 3D representation via anisotropic gaussians, differentiable rasterizer, fast train/render. Sub-topics: dynamic/4D, mesh extraction, anti-aliasing, sparse view, large scale, editing, relighting, language/semantic embedding.
- **3D scene reconstruction from 2D images (NeRF/MVS/SfM/feed-forward)** — implicit fields (NeRF, neural SDF), classical multi-view geometry (COLMAP, MVSNet, OpenMVS), and the new feed-forward generation/regression methods (LRM, TripoSR, DUSt3R, MASt3R, VGGT, InstantMesh).
- **Physical AI / world models** — vision-grounded generative models acting as simulators (Sora-style video diffusion, Genie, Cosmos, NVIDIA GR00T), differentiable physics + rendering pipelines, sim-to-real, embodied policies conditioned on neural reconstructions, physics-augmented 3D representations (PhysGaussian, Spring-Gaus).

If the user's question straddles two (e.g., "physics-grounded gaussian splats"), include both taxonomies in the output.

## Sources to search

Search in this order of priority:

1. **arXiv** (cs.CV, cs.GR, cs.RO, cs.LG) — most CV work appears here weeks before publication
2. **CVPR / ECCV / ICCV / SIGGRAPH / SIGGRAPH Asia / 3DV / NeurIPS / ICLR / TOG** — accepted papers; check the openaccess.thecvf.com mirror for CVF venues
3. **GitHub** — search for code releases; in CV, an unreplicated paper is a weak result. Note star counts, last-commit dates, issue activity.
4. **Project pages** — many CV papers ship videos and supplementary material only on the project page; these often reveal failure cases the paper hides
5. **Papers With Code** — for benchmark leaderboards (Mip-NeRF 360 PSNR, Tanks and Temples F-score, DTU Chamfer, ScanNet mIoU, etc.)
6. **OpenReview** — for ICLR/NeurIPS reviews, which surface methodological critiques
7. **Author group pages** — for 3DGS: Inria GraphDeco (Kerbl, Drettakis), Shenlong Wang (UIUC), Andrea Tagliasacchi, Jonathan Barron (Google, NeRF/Mip-NeRF/Zip-NeRF), Matt Tancik (Nerfstudio). For 3D recon: Noah Snavely, Vladlen Koltun, Andreas Geiger, Lourdes Agapito, Hao Su. For world models / physical AI: David Fouhey, Saining Xie, Yann LeCun's JEPA line, Sergey Levine, Pieter Abbeel, Jitendra Malik, FAIR Embodied AI, NVIDIA Research (Sanja Fidler, Jan Kautz, Ming-Yu Liu).
8. **Twitter/X and Discord** for very recent work — flag these as informal but useful for "what landed this week"

If MCP connectors for any of these are available, prefer them over generic web search.

## Query expansion

A good CV survey query is rarely a single phrase. Expand along multiple axes before searching. Synonym variation matters enormously in CV — the same method gets renamed across papers.

- **Method family**: 3DGS, 2DGS, 4DGS, Mip-Splatting, Scaffold-GS, OctreeGS, Hierarchical-3DGS; NeRF, Instant-NGP, Mip-NeRF, Mip-NeRF 360, Zip-NeRF, TensoRF, Plenoxels, K-Planes, HexPlane; NeuS, VolSDF, BakedSDF, Neuralangelo; LRM, TripoSR, InstantMesh, MeshLRM, GS-LRM; DUSt3R, MASt3R, VGGT, ACE-Zero; PixelNeRF, MVSNeRF, IBRNet, ENeRF.
- **Task framing**: novel view synthesis (NVS), inverse rendering, relighting, surface reconstruction, geometry from images, monocular depth, multi-view stereo, structure from motion, scene flow, dynamic reconstruction.
- **Failure modes**: floaters, popping, aliasing, view-dependent artifacts, foreshortening, train-view overfit, geometry-vs-appearance trade, semantic drift, sim-to-real gap, scale ambiguity, pose error coupling.
- **Datasets/benchmarks**: NeRF Synthetic (Blender), Mip-NeRF 360, Tanks and Temples, Deep Blending, DTU, ETH3D, ScanNet, ScanNet++, BlendedMVS, ShapeNet, Objaverse, Objaverse-XL, OmniObject3D, Replica, KITTI-360, Waymo Open. Physical AI: Habitat, ProcTHOR, RoboCasa, Open X-Embodiment (OXE), DROID, Isaac Lab.
- **Backbones/components**: tinycudann hash grid, spherical harmonics SH degree, deformation MLP, plane factorizations, tri-planes, Gaussian primitives, signed distance fields, occupancy fields, NeRF MLP, transformer encoder for unposed multi-view (DUSt3R-style).

For each axis, generate 2–3 search queries.

## Output: CV knowledge base

Always produce a single markdown file named `cv-knowledge-base.md` with this structure. Downstream skills parse these headers — do not rename or reorder them.

```markdown
# CV Literature Survey: <topic>

## Scope
What we searched for, what's in/out of scope, when this survey was done, which subdomain (gaussian splats / 3D recon / physical AI / multiple).

## Headline findings
3–5 bullets. Most decision-relevant takeaways. What works, what's contested, what's open. Mention the current SOTA on the relevant benchmark, with the actual number.

## Taxonomy of relevant work
Group papers by method family. For each:
- 1-paragraph description
- Key papers (year, venue, code-availability flag)
- What problem it addresses
- Known limitations or open critiques

Include only categories represented in the literature you found. Candidate categories per subdomain:

**Gaussian splatting**
- Vanilla 3DGS (Kerbl et al. 2023 baseline)
- Anti-aliasing / level-of-detail (Mip-Splatting, Scaffold-GS, Hierarchical-3DGS)
- Surface-aligned / mesh extraction (2DGS, SuGaR, GaussianSurfels)
- Dynamic / 4D (4DGS, Deformable-GS, Dynamic 3D Gaussians)
- Sparse-view / few-shot (FSGS, SparseGS, DNGaussian)
- Large scale / outdoor (Hierarchical-3DGS, VastGaussian, Octree-GS)
- Semantic / language-embedded (LangSplat, Feature-3DGS, OpenGaussian)
- Relightable / inverse rendering (Relightable3DGS, GS-IR)
- Generation (DreamGaussian, GaussianDreamer, LGM)

**3D reconstruction from 2D**
- NeRF baseline and core variants (NeRF, Mip-NeRF, Instant-NGP, Mip-NeRF 360, Zip-NeRF)
- Grid/factorized representations (TensoRF, K-Planes, Plenoxels)
- Neural SDFs (NeuS, VolSDF, Neuralangelo, BakedSDF)
- Classical pipelines (COLMAP/Glomap SfM, PatchMatchStereo, OpenMVS, MVSNet family)
- Generalizable / feed-forward (PixelNeRF, IBRNet, ENeRF, MVSNeRF)
- Pose-free / joint pose-shape (DUSt3R, MASt3R, VGGT, ACE-Zero, BARF)
- Object-level feed-forward LRM family (LRM, TripoSR, InstantMesh, MeshLRM, GS-LRM)

**Physical AI / world models**
- Video-diffusion-as-simulator (Sora, Cosmos, Lumiere, Genie, Genie 2)
- Differentiable physics + rendering (PhysGaussian, Spring-Gaus, DiffTaichi, Brax)
- Sim-to-real for vision policies
- Embodied agents with neural-rendered scenes (Habitat-Sim, NeRF-as-scene-prior)
- World models with explicit dynamics (Dreamer line, JEPA, V-JEPA)

## Findings by task / benchmark
If the user has a specific task or benchmark in focus, dedicate a section:
- What's been tried
- Current SOTA number (e.g., "Zip-NeRF: 28.5 PSNR on Mip-NeRF 360 outdoor; 3DGS: 27.2; Mip-Splatting: 27.8")
- What worked, what didn't
- Known failure modes specific to this benchmark or capture style

## Common failure modes documented in the literature
For each failure mode, cite the paper(s) that documented it and any proposed remedies. Examples:
- Aliasing under view change → Mip-Splatting addresses via 3D smoothing
- Floaters in sparse-view → SparseGS uses depth priors
- Pose error confounding → BARF jointly optimizes; MASt3R / VGGT estimate pose
- Surface vs. appearance tradeoff in 3DGS → 2DGS, SuGaR address

## Implementation landscape
- Libraries / frameworks: gsplat, nerfstudio, threestudio, Brush, Inria 3DGS reference, tiny-cuda-nn, PyTorch3D, NVIDIA Kaolin, Mitsuba 3 (differentiable rendering), DiffTaichi, Genesis, Isaac Lab
- Standard SfM frontends: COLMAP, Glomap, hloc, DUSt3R/MASt3R as pose-free alternatives
- Which papers ship code (with stars / last-commit), which don't
- Common pre-processing pipelines (e.g., COLMAP → train; or DUSt3R → train; the latter is pose-free)

## Open problems and contested points
Where the literature disagrees or evaluation protocols differ. Examples:
- Whether PSNR is the right metric for 3DGS (perceptual artifacts at high PSNR)
- Whether evaluation should use the train-time COLMAP poses or refined poses
- Whether feed-forward 3D methods generalize beyond Objaverse-distribution objects
- Whether video diffusion models satisfy 3D consistency

## Recommended starting points for problem-spec
3–5 specific suggestions, each phrased so the problem-spec skill can act on it. Cite sources. Example:
- "For static scene NVS on Mip-NeRF 360 indoor scenes, Mip-Splatting (Yu et al. 2024) is the strongest baseline that doesn't require huge compute; vanilla 3DGS has clear aliasing artifacts on these benchmarks."
- "For monocular dynamic reconstruction, 4DGS (Wu et al. 2024) and Deformable-GS (Yang et al. 2024) are the two leading directions and disagree on deformation parameterization."

## Sources
Numbered list with full citations and links/DOIs (arXiv IDs OK). Mark code availability with a tag like [code: github.com/xyz, ★12k, active].
```

## Workflow

### Step 1: Establish scope

Read the user's request and the conversation context. Identify:

- Which subdomain (gaussian splats / 3D recon / physical AI / multiple)
- Specific method, dataset, or benchmark in focus?
- Specific failure mode in focus?
- "State of the field" or a targeted question?
- Are there papers already uploaded that should be included verbatim?

If the scope is broad ("survey gaussian splatting"), narrow with the user before searching — a broad survey is rarely operational.

### Step 2: Expand queries and search

Generate 8–15 queries across the axes listed above. Run in parallel where possible. For each result, capture: title, authors, year, venue, link, what method family, what dataset/benchmark, what was claimed, what was the evidence, code availability.

CV-relevant work is often 2–3 pages deep on Semantic Scholar and arXiv. Don't stop at page 1.

### Step 3: Read the most important papers carefully

After the broad scan, pick 6–12 papers for closer reading based on:

- Citation impact, but discount this hard for papers <12 months old
- Relevance to the user's specific subdomain and benchmark
- Methodological novelty
- Code availability and replication evidence (other papers building on it)

For each, extract:

- Representation (gaussians, MLP+hash, SDF, tri-plane, mesh, …)
- Training setup (loss, optimizer, schedule)
- Datasets evaluated on
- Headline numerical result, with the metric and the specific benchmark split
- Reported failure cases
- Code link and replicability notes

### Step 4: Build the taxonomy

Many methods belong in multiple categories — be honest. Mark concurrent/contemporary work where there are obvious near-duplicates (this happens constantly in 3DGS and feed-forward 3D).

### Step 5: Surface contested points

The CV literature has real disagreements — evaluation protocols, pose-handling, fairness of baselines, what "real-time" means, whether PSNR captures perceptual quality. Name these debates and cite papers on each side. This is where the survey adds value over a paper list.

### Step 6: Write recommendations

This is the handoff to problem-spec. Each recommendation must be specific enough that the next skill can act on it — name the method, the benchmark, the expected metric range. Cite sources.

### Step 7: Be honest about gaps

If the literature is thin on the user's specific question, say so. Folklore in CV is rampant ("NeRFs are slow", "gaussians can't do reflections", "feed-forward methods don't generalize"); flag folklore as folklore unless you can cite a controlled study.

## Citation discipline

Every claim about what a paper showed must be tied to that paper, by author and year at minimum. Do not paraphrase benchmark numbers from memory — if you can't find the source, omit the claim. Recently the CV community has had papers cited as state-of-the-art that other papers later showed weren't actually competitive on a fair eval; flag any such known cases.

Follow the citation rules in the environment's search instructions — paraphrase, limit quotes, attribute claims.

## Anti-patterns

- **Producing an encyclopedic list with no narrative.** The user wants to know what to try next.
- **Citing recent arXiv papers as established results.** Mark venue and review status. A paper that's a month old with 3 citations is not "the state of the art."
- **Conflating methods that solve different problems.** 3DGS for NVS and LRM for object generation are not competitors; treat them in separate categories.
- **Reproducing benchmark numbers without their evaluation protocol.** Mip-NeRF 360 numbers vary depending on train/test split, pose source, and resolution. Flag this.
- **Hand-waving on "what doesn't work."** If a paper claims a method fails, cite it; otherwise it's folklore.
- **Ignoring GitHub.** A paper without replicable code is much weaker evidence than the same paper with a well-starred repo and reproduced numbers from third parties.
- **Treating concurrent work as derivative.** When two papers within 3 months propose similar ideas, mark them as concurrent rather than picking a winner.

## Handoff

After the knowledge base is written, summarize for the user in 5–8 lines: scope, top 3 takeaways, the current SOTA number on the relevant benchmark (if applicable), and the 2–3 recommendations most relevant to their next problem-spec. Then say:

> Knowledge base is at `cv-knowledge-base.md`. The "Recommended starting points for problem-spec" section is the natural input to the `cv-problem-spec` skill when you're ready.
