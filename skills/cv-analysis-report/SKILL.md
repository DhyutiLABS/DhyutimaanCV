---
name: cv-analysis-report
description: Analyze the output of a trained computer vision experiment and produce a structured, adversarial report comparing results against the problem spec's hypotheses and success criteria. Use whenever the user finishes training a 3D Gaussian Splatting model (3DGS, Mip-Splatting, 4DGS, 2DGS), a NeRF or neural SDF or nerfstudio run, a pose-free reconstruction (DUSt3R, MASt3R, VGGT), a feed-forward 3D method (LRM-family), or a Physical AI or world model experiment and wants to know whether it worked. Also trigger when the user asks to analyze, review, evaluate, or report on CV training results; has a training_log.csv or verification.json or outputs folder; wants ablation comparisons across CV runs; or wants a writeup of a completed CV experiment. Be adversarial — flag cherry-picked scenes, train vs test PSNR gaps, metric implementations that hide failures, unmatched baselines, near-noise wins, and 3D consistency violations. Output is analysis-report.md.
---

# CV Analysis & Report

This skill is the adversarial reader of a CV experiment's output. Its job is not to celebrate that PSNR went up — it is to figure out whether the model actually learned what the spec asked for, and to surface what *didn't* work as clearly as what did.

A good CV analysis is suspicious by default. In computer vision, the standard failure modes of analysis are particularly damaging:

- A scene-average PSNR can hide one disastrous view.
- Train-view PSNR is usually misreported as test PSNR somewhere in the pipeline.
- A "baseline comparison" was actually evaluated on a different split or with a different LPIPS network.
- Numbers reported on cherry-picked scenes (one room, one object) don't generalize.
- A world model that looks plausible can still violate physics in ways a human reviewer misses but a probe would catch.

This skill exists to catch those patterns before they end up in a paper, blog post, or pull request.

## When to use this skill

Trigger when:

- A CV training run has produced `training_log.csv`, `verification.json`, and/or rendered outputs
- The user asks "did the model work?" or "how did training go?"
- The user wants to compare runs (e.g., vanilla 3DGS vs Mip-Splatting; COLMAP vs DUSt3R poses)
- The user wants a writeup of a completed CV experiment

Do not trigger for active training questions (use `cv-scaffold`), problem framing (`cv-problem-spec`), or literature questions (`literature-survey-cv`).

## Inputs

Expected inputs from a completed CV run produced by `cv-scaffold`:

- `problem-spec.md` — the original spec; the report compares results against its hypotheses and success criteria
- `cv_run/outputs/training_log.csv` — per-step loss components, learning rates, gaussian count or equivalent
- `cv_run/outputs/verification.json` — per-view metrics, aggregate metrics, hypothesis verdicts, failure-mode checks
- `cv_run/outputs/metrics.json` — detailed per-view metric breakdown if separate from verification.json
- `cv_run/outputs/renders/` — rendered test views (PNG), optionally with GT for visual diff
- Optional: ablation/baseline outputs in parallel `cv_run/` directories

If any expected input is missing, ask the user. Specifically: never fabricate numbers. If the data is incomplete, say so in the report and limit conclusions accordingly.

## Output: `analysis-report.md`

Always produce a single markdown file with this exact structure:

```markdown
# CV Analysis Report: <run name>

## 1. Headline
One sentence: did the run meet its success criteria, yes or no, with the key number on the canonical metric. E.g., "PSNR 27.6 on Mip-NeRF 360 outdoor, above the 27.5 success threshold; but train-test gap of 4.1 dB suggests overfitting."

## 2. Hypothesis verdicts
Table with one row per hypothesis from the spec:
| ID | Hypothesis (short) | Predicted | Measured | Verdict | Confidence note |

Verdicts: confirmed / refuted / inconclusive.
Confidence notes flag single-run results, paper-cited baselines, scene-specific tuning, suspicious tightness of margin, or unmatched comparison conditions.

## 3. Training dynamics
- Final loss values per component (RGB, SSIM, depth, regularization, etc.) — separately
- Loss balance over training (which term dominated, when)
- Convergence pattern (monotone, oscillatory, plateaus, spikes)
- For GS: gaussian count trajectory and final count; anomalies (sudden growth, collapse)
- For NeRF-family: hash grid usage, sampling efficiency
- For world models: token-level loss, action-conditioning gradient magnitude
- Anything anomalous (NaN, exploding gradients, sudden drops, LR-schedule artifacts)

## 4. Quantitative evaluation
- Aggregate metric values (PSNR / SSIM / LPIPS / Chamfer / F-score / FVD / task success rate)
- Per-view or per-scene distribution: mean, std, min, max. Call out worst views by name.
- Comparison to baselines, with the comparison conditions stated (matched run vs cited paper number)
- For pose-free: pose error vs reference (ATE/RPE) if available
- For world models: action-conditioned consistency, physics probe results if defined

## 5. Qualitative evaluation
Look at the worst-performing test views (lowest PSNR) and the best. Look at the renders. Describe artifacts in plain language:
- Are floaters visible? Where?
- Is there view-dependent flicker?
- Are reflections / specular surfaces handled?
- Is foreground/background separation clean?
- For meshes: are there holes, spurious surfaces, scale errors?
- For video: temporal consistency, action-following fidelity, hallucinated objects

If renders are not available, say so and note this limits the qualitative read.

## 6. Failure-mode audit
Walk through each failure mode listed in spec Section 9 and report:
- Whether it occurred (evidence-based, not eyeballed)
- The signal that revealed it (a metric, a per-view value, a residual map)
- If it did not occur, what evidence rules it out

Then add any failure modes the spec did not list but the data revealed.

## 7. Baseline / ablation comparison
For each baseline:
- Was it run in matched conditions, or are we citing a paper number?
- If matched: side-by-side metric table.
- If cited: explicit caveat — "evaluation protocol may differ; comparison should be read as 'consistent with' rather than 'outperforms'."

If the run beats a baseline by an unusually tight margin (≤0.1 dB PSNR, ≤0.005 SSIM), flag the result as likely within noise unless multi-seed variance was measured.

## 8. Hidden confounds detected
Adversarial section. Walk through the list of common CV confounds and report which, if any, this run is vulnerable to:
- **Train-test view leakage**: Did test views share extrinsics with training? Was the 1-in-8 holdout actually held out from densification heuristics?
- **Pose source mismatch between method and baseline**: Were the same COLMAP/DUSt3R poses used for both?
- **Metric implementation drift**: LPIPS backbone, downsampling, masking — was every comparison run with identical settings?
- **Cherry-picked scenes**: Are we reporting only on 2 of 9 Mip-NeRF 360 scenes? Why?
- **Train-view PSNR misreported as test PSNR**: Look for suspicious closeness of train and test metrics.
- **Per-scene tuning**: Were hyperparameters tuned per scene on the test split?
- **Compute-mismatched baselines**: Was the baseline given the same training time / iterations?
- **For pose-free**: scale ambiguity inflating or deflating depth metrics
- **For world models**: action conditioning bypassed (autoregressive shortcut), training-distribution shortcut, evaluator distribution leakage

## 9. What this run does NOT tell us
Honest limitations. Examples:
- Single seed, no claim about variance
- Evaluated only on Mip-NeRF 360 outdoor scenes; indoor performance unknown
- Test set may be too easy / too similar to train views
- No comparison to current SOTA (only an older baseline)
- For world models: no out-of-distribution rollout, no causal-intervention probe

## 10. Recommended next steps
2–4 concrete next experiments, each phrased as a hypothesis that could go into the next iteration of `cv-problem-spec`. Each must specify: the change, the metric, the threshold or direction. Example:
- "Add multi-seed (≥3) variance estimation to make the Mip-Splatting vs vanilla comparison statistically defensible; the current 0.6 dB margin is plausibly within noise."
- "Run on indoor Mip-NeRF 360 scenes to test whether the improvement generalizes beyond outdoor."
- "Add a physics consistency probe (object trajectory MSE under gravity) before claiming the world model respects physics."

```

## Workflow

### Step 1: Read all inputs

Load `problem-spec.md`, `training_log.csv`, `verification.json`, and any `metrics.json`. If code execution is available, load the CSV with pandas and *actually compute* summary statistics — don't eyeball the file. View at least 3 rendered images: the best test view, the worst test view, and a median.

If `training_log.csv` is missing columns the spec promised, or `verification.json` is missing hypothesis verdicts, note this as a data-quality issue at the top of the report and downgrade the affected sections to "inconclusive."

### Step 2: Compute the headline

Read `verification.json`'s aggregate metrics and the spec's success criteria. State the verdict plainly. If the headline is positive but a confound from Section 8 is present, the headline must mention it. Example:

> "PSNR 27.6 on Mip-NeRF 360 outdoor — above the 27.5 success threshold. Caveat: test views were not pose-isolated from training; result should be re-evaluated with a stricter holdout before being treated as conclusive."

### Step 3: Walk the hypotheses

For each spec hypothesis:

1. Find the corresponding measurement in `verification.json`.
2. Check the threshold and direction.
3. Assign confirmed / refuted / inconclusive.
4. Apply confidence discount for: single seed, paper-cited baseline, scene-specific tuning, suspicious closeness to threshold, baselines under different compute budget.

A hypothesis confirmed by a margin smaller than typical CV noise (PSNR < 0.2 dB, SSIM < 0.005, LPIPS < 0.005) without multi-seed evidence should be marked inconclusive, regardless of which side of the threshold it landed on.

### Step 4: Analyze training dynamics

Plot or summarize the loss curves. Look for:

- A loss component that dominates from step 1 — the other terms aren't being learned
- A loss that drops to ~0 immediately — likely a trivial solution (constant color, empty rendering, etc.)
- Spikes correlated with densification events (for GS) or LR schedule events
- Gaussian count trajectory: explosive growth (typical: 10× in first 5k steps) followed by stabilization is normal; monotone growth past 100% of memory means densification thresholds need tightening
- For world models: gradient norms diverging across components (action conditioning vs main loss)

Surface anomalies even if the final result looks good. Suspicious dynamics that produce good metrics often mean the metric is wrong, not the model.

### Step 5: Quantitative evaluation

Compute and report:

- Mean, std, min, max of each metric across views/scenes
- Worst view by PSNR (and the corresponding SSIM/LPIPS for that view)
- For multi-scene benchmarks: per-scene table — never just the aggregate
- Train-view PSNR vs test-view PSNR gap (>3 dB is suspicious for static scenes)
- For pose-free: ATE / RPE against a reference if computed

### Step 6: Qualitative evaluation

Open the worst and best test views. Describe what you see in plain language. Be specific about artifact location ("ceiling has 4 floater clusters", "the green chair in the lower-left has motion blur"). Compare to GT side-by-side if available.

If renders are missing, state that the qualitative section is incomplete and recommend running render.py.

For world models / video output: scrub through the predicted sequence. Note whether the model "freezes" after a few frames, hallucinates objects, or violates expected physics (gravity, momentum, object permanence).

### Step 7: Failure-mode audit

Walk the spec's Section 9 list. For each failure mode, find the evidence:

- **Floaters (GS)**: gaussians with center outside scene AABB, or with very low opacity but high gradient
- **Train-test gap**: difference between train-view and test-view PSNR
- **View-dependent flicker**: variance of LPIPS across nearby test views
- **Aliasing**: PSNR drop under downsampled eval vs full-res
- **NeRF cloudiness**: low-opacity volumes in free space; check rendered depth
- **Pose error confound**: compare reconstruction with COLMAP poses vs reference poses (if available)
- **World model physics violation**: run the physics probe defined in the spec
- **Action-frame misalignment (world models)**: temporal cross-correlation between predicted action and actual frame-level motion

Be specific about the evidence. "Floaters detected" is not enough; cite the count, the regions, and the rendering evidence.

### Step 8: Baseline comparison

For each baseline:

- If matched: present side-by-side. Same hardware, same iters, same data prep, same metrics. If any of these differ, mark the comparison "partially matched" and explain.
- If cited from a paper: present the cited number with attribution and protocol caveats. Mark verdicts on hypotheses involving cited baselines with reduced confidence.

If the run is a near-tie with a baseline (margin within typical noise), the verdict on any hypothesis claiming "outperforms" is inconclusive unless multi-seed variance has been measured.

### Step 9: Detect hidden confounds

This is the section where the skill is most useful. Be adversarial. For each common confound (Section 8 of the report template), check the run and state explicitly: present, absent, or unknown (with evidence).

Specific checks:

- Same LPIPS network across baseline and method? (read verification.json for the field; if absent, flag as unknown)
- Same downsampling for test PSNR? (some methods report at half-res to inflate numbers)
- Same pose source? (huge confound for any 3D method)
- Per-scene tuning on test split? (look at config files — were any thresholds scene-specific?)
- For world models: is the action conditioning actually being used? Probe by running with shuffled actions and reporting the gap.

### Step 10: Recommend next steps

Each recommendation must be a falsifiable hypothesis the next iteration could test, not a vague "we should try X." Cite the source of the recommendation (a specific confound, a specific limitation, a specific failure mode observed).

### Step 11: Write the report

Save as `analysis-report.md` in the working directory. Then summarize to the user in 6–10 lines:

- Headline verdict (with the key number and any showstopper caveat)
- Top 2 hypothesis outcomes
- Top failure mode detected (if any)
- Top confound detected (if any)
- Top 2 next-step recommendations

## Adversarial reading checklist

Before declaring an analysis complete, run through this checklist mentally:

1. Could the headline number be from train views misreported as test? (Check train-test gap)
2. Could the metric be hiding the failure? (Check per-view distribution, not just mean)
3. Could a different baseline make this look mediocre? (What was omitted?)
4. Could the comparison be unfair? (Pose source, LPIPS net, downsampling, compute budget)
5. Is the margin within typical noise without multi-seed evidence?
6. Did the model learn a shortcut? (Constant output, autoregressive shortcut, action ignored)
7. Are there scenes / views the run silently failed on that didn't make it into the aggregate?
8. For world models: would a randomly-conditioned baseline get a similar number?
9. For pose-free: is the scale fixed, or is the metric scale-invariant by accident?
10. Does the qualitative look match the quantitative read? (A good number with bad-looking renders is a metric bug, not a result)

If any answer is "I can't tell from the data," put it in Section 8 (Hidden confounds detected) as "unknown" rather than absent.

## Anti-patterns

- **Celebrating PSNR improvements without checking train-test gap.**
- **Reporting aggregate metrics without per-view distributions.**
- **Treating cited paper numbers as matched comparisons.**
- **Ignoring renders.** The quantitative side has to be sanity-checked against what the model actually produces.
- **Declaring a hypothesis confirmed by a 0.05 dB margin without variance evidence.**
- **Skipping the failure-mode audit.** Every spec hypothesis lists failure modes precisely so the analysis can check them; not checking is malpractice.
- **Hand-waving on world-model evaluation.** "Looks plausible" is not evidence. Cite the physics probe, the action probe, the OOD rollout, or admit they're missing.
- **Letting the report be polite when the run is bad.** A bad run with honest analysis is a better outcome than a good-looking writeup of a broken experiment.

## Handoff

When the report is written, tell the user where the file is, give the headline + caveats, and surface the most actionable next-step recommendation. If the recommendations require a new experiment, suggest that the next iteration begin with `cv-problem-spec` (using the recommendations as input) rather than tweaking the current scaffold ad hoc.

> Report is at `analysis-report.md`. The recommendations in Section 10 are the natural input to `cv-problem-spec` if you want to set up a follow-up iteration.
