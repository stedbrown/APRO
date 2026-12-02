# APRO

**Autonomous Porting & Rendering Optimizer**

APRO gives an AI coding agent a repeatable way to improve an existing port, renderer, emulator, or compatibility layer. It tells the agent how to capture a baseline, identify a bottleneck, test one change, and decide whether to keep it. The repository supplies a [master prompt](PROMPT.md) and an [experiment record](docs/experiment-template.md). Build commands, workloads, and profiling tools come from your project.

## Objectives

- **Minimize development time.**
- **Maximize rendering performance.**
- **Maximize graphical fidelity.**
- **Minimize computational waste.**

## Start with one workload

1. Open your own project in a coding agent with access to its working tree. Pick a reproducible workload such as a camera replay, renderer sample, or shader fixture.
2. Copy the content between the master prompt’s `BEGIN` and `END` markers into the agent. Fill in the project revision, target platform, build and test commands, and benchmark command when known. Leave unresolved fields as `AUTO`.
3. Tell the agent what to reproduce and what counts as success. Use the same scene, quality settings, output and internal resolution, cache condition, and capture window for both revisions.
4. Ask it to establish the baseline, then make one small change in an isolated branch or worktree. Record the run pairs, correctness checks, and decision using the experiment record.

For a first session, paste an instruction like this after the master prompt and substitute your project details.

```text
Workload: a fixed 90-second camera replay on the target machine.
Symptom: long frames while new geometry streams in.
First reproduce the issue and identify the limiting stage from a trace.
Keep resolution and quality fixed. Disable frame generation for the comparison.
Before editing, record the baseline and propose one measurable hypothesis.
```

```mermaid
flowchart LR
    A[Reproduce and profile] --> B[Predict an effect]
    B --> C[Patch one hypothesis]
    C --> D[Run matched tests]
    D --> E{Meets the gates?}
    E -->|Yes| F[Keep and revalidate]
    E -->|No or uncertain| G[Revise or discard]
    F --> H[Record evidence]
    G --> H
    H --> B
```

## Estimate the payoff before editing

Use [Amdahl’s law](https://doi.org/10.1145/1465482.1465560) to estimate the effect of making **one serial part** faster. If a 40 ms baseline spends 60% of its time in that part and it becomes 3× faster, the model gives `40 × (0.40 + 0.60 / 3) = 24 ms`. Even eliminating that cost leaves a floor of 16 ms. For overlapping CPU and GPU work, inspect a synchronized trace to find the limiting path before choosing what to optimize.

![Amdahl model for a 40 ms baseline. A threefold speedup of the part accounting for 60% of the baseline predicts 24 ms.](images/amdahl-frame-budget.png)

## Make the decision with matched runs

This synthetic example compares the same workload and quality settings across three baseline/candidate pairs. The example requires at least a 5% reduction in mean interframe time, a mean paired p99 regression of at most 2 ms, and passing correctness checks.

| Run pair | Baseline mean | Candidate mean | Baseline p99 | Candidate p99 |
| --- | ---: | ---: | ---: | ---: |
| 1 | 24.1 ms | 21.2 ms | 38 ms | 45 ms |
| 2 | 24.0 ms | 21.0 ms | 39 ms | 46 ms |
| 3 | 24.2 ms | 21.1 ms | 40 ms | 47 ms |

![In the synthetic runs, the average mean interframe time falls from 24.1 to 21.1 ms and the average run-level p99 rises from 39 to 46 ms.](images/benchmark-decision.png)

The candidate improves the mean by **12.4%** and increases the average run-level p99 by **7 ms**, exceeding the 2 ms limit. APRO would send the patch back for investigation. Here p99 is calculated per run and summarized across the three pairs. In a real experiment, retain the pair-level data, report variability, and rerun an integrated patch on held-out workloads.

## Get reliable results

| Situation | How to use APRO |
| --- | --- |
| The build or workload fails | Reproduce and fix the earliest blocker. Save the commands, logs, and revision before attempting performance work. |
| FPS rises while the workload feels uneven | Measure rendered, presented, and displayed rates separately where possible. Inspect interframe percentiles and individual spikes. Record counts, frame stream, and timing source. |
| Rendering changes | Match camera, exposure, resolution, and timing before visual comparisons. Use a shader fixture with matched inputs and explicit tolerances to isolate numerical differences. Check a complete scene before accepting the change. |
| The improvement is close to run-to-run variation | Increase the capture length for noisy percentiles or add independently repeated pairs. Alternate run order and keep cache state and power settings comparable. Treat unresolved results as inconclusive. |
| Several settings or patches compete for GPU time | Screen comparable candidates cheaply, then reserve enough budget to repeat the full workload and run independent validation. Consider Bayesian optimization only for a defined search space with comparable observations. |
| The investigation spans several sessions | Save each revision, workload, verified result, remaining budget, and next action. On restart, verify that the checkpoint still matches the current setup. |

The charts are illustrative. The [chart generator](examples/generate_charts.py) contains the model and synthetic data. With Pillow 10.1 or later installed, run `python examples/generate_charts.py` from this repository to regenerate both PNGs.

See the [contribution guide](CONTRIBUTING.md) to propose a focused improvement or share a reproducible experiment.
