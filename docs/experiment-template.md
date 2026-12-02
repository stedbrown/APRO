# Experiment record

Copy this template into the porting project's experiment log. Complete one record per hypothesis, workload, and quality profile. Record unavailable measurements as `unknown`.

## Change and success criteria

- Experiment ID and subsystem
- Baseline and candidate revisions, build configuration, and patch scope
- Measured symptom, hypothesis, and predicted effect
- Practical improvement threshold, tolerated regressions, and required correctness checks
- Search space, seed, screening stage, and resource budget when using automated search

## Reproduction

- OS, CPU, GPU, RAM, VRAM, driver, toolchain, and profiler version
- Build, test, and benchmark commands with local paths and secrets removed
- Workload and reproducibility details such as scene, input sequence, seed, and duration
- Graphics preset, output resolution, internal resolution or range, upscaler, frame generation, FPS cap, and VSync
- Cache state and reset procedure, warmup, capture length, pair count, run order, and power mode
- Timing source, percentile estimator, and capture or reference provenance when shareable

## Results and decision

| Metric | Baseline runs | Candidate runs | Paired effect and variability |
| --- | --- | --- | --- |
| Rendered FPS | | | |
| Mean and p50/p95/p99 interframe time (ms) | | | |
| CPU and GPU timings (ms) | | | |
| Peak RAM and VRAM (MiB) | | | |
| Startup time (ms) | | | |
| Crashes and errors with test exposure | | | |

- Presentation and display rates, with generated or dropped frames when available
- Visual outcome and reference type, including artifacts and areas inspected
- Shader fixture, reference, tolerances, and failing inputs when using differential tests
- Correctness and smoke test results with held-out scenes and integration results where available
- Independent reviewer and reproduced checks, or validation pending
- Limits of the evidence, decision (accept, revise, reject, or inconclusive), rollback, and next step
- Checkpoint with candidate revision, open dependencies, and remaining budget
