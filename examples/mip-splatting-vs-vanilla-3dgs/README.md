# Example: Mip-Splatting vs vanilla 3DGS on Mip-NeRF 360 outdoor

This folder is a worked end-to-end example of the DhyutimaanCV pipeline. The four contract artifacts are shown verbatim so a contributor can see what each phase produces before invoking the skills on their own work.

**The setup**: a small CV ablation — does Mip-Splatting (Yu et al. 2024) actually reduce aliasing artifacts versus vanilla 3DGS (Kerbl et al. 2023) on outdoor scenes from Mip-NeRF 360, under matched compute?

## What's here

```
mip-splatting-vs-vanilla-3dgs/
├── README.md                  # this file
├── cv-knowledge-base.md       # output of literature-survey-cv
├── problem-spec.md            # output of cv-problem-spec
├── verification.json          # output of cv-scaffold's verify.py (illustrative)
└── analysis-report.md         # output of cv-analysis-report
```

**Note**: `verification.json` here is illustrative — the numbers are realistic but not from an actual run. The structure and schema match what `cv-scaffold` produces.

## How to read this

1. **`cv-knowledge-base.md`** — what the survey skill produced. Note the subdomain (GS), the recommendation that motivates the experiment, and the named SOTA numbers.
2. **`problem-spec.md`** — how the survey output became a falsifiable spec. Note Section 7 (hypotheses) — each is a single sentence with intervention, metric, threshold, and benchmark.
3. **`verification.json`** — what the scaffold's verification harness writes. Note the per-view metrics, the hypothesis verdicts, and the failure-mode audit.
4. **`analysis-report.md`** — the adversarial reading. Note how the headline leads with the more diagnostic number (train-test gap), not just the headline PSNR.

## How to reproduce this with your own scene

Run the four skills in order:

```text
You: "Survey recent work on Mip-Splatting vs vanilla 3DGS on Mip-NeRF 360 outdoor."
Claude: [runs literature-survey-cv → writes cv-knowledge-base.md]

You: "OK, write a problem spec to test whether Mip-Splatting actually beats vanilla 3DGS here."
Claude: [runs cv-problem-spec → writes problem-spec.md]

You: "Looks good. Scaffold the code."
Claude: [runs cv-scaffold → generates cv_run/ codebase]

[You run the training. When done:]

You: "Analyze the run."
Claude: [runs cv-analysis-report → writes analysis-report.md]
```

Each skill stops at the artifact boundary; you can refine each artifact before moving on.
