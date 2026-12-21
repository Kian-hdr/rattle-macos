# Apple Silicon application benchmarks

## Alpha.2 native M5 continuation

December 22, 2026 on a physical Apple M5 running macOS 27.2.1 (`arm64`). The compiler source and binary hashes are in [metrics.json](results/m5_final/metrics.json). All 104 executions matched the public oracle (301,988 responses), including the five holdouts, each large workload and one warmup plus five randomized long repetitions per workload and variant. Warmup runs are excluded from long-run medians. Rattle workers were built with O3 and `--no-fallback`; `rustc` 1.99.1 (`aarch64-apple-darwin`) used the same source at O3, one codegen unit and thin LTO.

| Long workload | 0806b33fd CPU (s) | 120dd1713 CPU (s) | Alpha.2 CPU (s) | Rust CPU (s) |
|---|---:|---:|---:|---:|
| Invoice | 2.639075 | 2.937315 | 2.562720 | 0.425951 |
| Access log | 3.473163 | 3.326407 | 3.153439 | 0.488195 |
| Telemetry | 2.251808 | 2.399731 | 2.299686 | 0.286900 |

Geometric-mean CPU ratios are 1.0356× speedup over 0806b33fd and 1.0805× over 120dd1713. Alpha.2 CPU cost is 6.7789× Rust. The exact worker sizes in that order are 838,608, 789,360, 838,608 and 518,280 bytes. The ratios are load-sensitive and telemetry is slightly slower than 0806b33fd. [Raw sanitized records](results/m5_final/records.json), [medians and dispersion including elapsed and RSS](results/m5_final/summary.json), [input and binary manifest](results/m5_final/manifest.json).

The logical-immediate encoder reduced median compile CPU from 32.41 to 31.76 seconds across three measured builds for each compiler after warmup, with identical emitted worker hashes in all eight executions. [Compile records](results/m5_final/compile_records.json). Additional native tests passed 70/70 frame cases, 256/256 ABI cases and 256/256 scalar-select cases; the full 210-crate stage 2 and stage 3 signed compiler binaries were byte-identical. Native sampling validated 12,288 additional responses, with all 5,618 samples accounted for. [Fixture summary](results/m5_final/fixture_summary.json) and [profile summary](results/m5_final/profile_summary.json).

Reproduce on native Apple Silicon using isolated source builds for the exact revisions and the pinned benchmark. Build each Rattle worker with `research/arm64_optimizer/build-worker.sh SOURCE OUTPUT --no-fallback`; compile the same Rust-dialect source with its first directive removed using `rustc +1.99.1 --edition=2024 -C opt-level=3 -C codegen-units=1 -C lto=thin`. Then run the prebuilt-worker harness with the generated worker paths, benchmark checkout and generated fixture directory:

```bash
python3 research/apple_silicon/measure_prebuilt.py \
  --benchmark-repo /path/to/pinned-benchmark --fixtures /path/to/fixtures \
  --worker baseline=/path/to/0806-worker --worker friend=/path/to/120dd-worker \
  --worker final=/path/to/alpha2-worker --worker rust=/path/to/rust-worker \
  --output build/m5-reproduction --long-reps 5
```

These are empirical unproved application builds. The exact native machine-code correspondence remains open.

## Historical alpha.1 results

December 21, 2026. Apple M5, macOS 27.2.1. These experiments compare unproved application builds using matched inputs and outputs. The first run compared four historical Rattle variants and same-source Rust. The second compared the prior stack-optimized worker, experimental O3 per-crate MIR, whole-program MIR and same-source Rust. Compare variants **within the same run**; system load and thermal variation can change absolute measurements across runs.

| Long workload | Prior stack (s) | Per-crate MIR (s) | Whole-program MIR (s) | Rust (s) |
|---|---:|---:|---:|---:|
| Invoice | 10.96587 | 2.75070 | 2.76760 | 0.42396 |
| Access log | 14.69770 | 3.51746 | 3.45954 | 0.48481 |
| Telemetry | 8.71722 | 2.45137 | 2.50333 | 0.29672 |

Each-crate geometric mean of the three pairwise CPU ratios is **3.898×** vs prior stack. Whole-program is **3.885×**. Against Rust, the each-crate candidate still consumes **7.299×** the process CPU time. Each-crate CPU reductions for the three workloads are about 74.9%, 76.1%, and 71.9%. The candidate worker is 805,776 bytes vs 641,616 bytes (+25.6%). In one build per configuration, the prior stack took 12.56 s, per-crate 20.26 s, whole-program 20.15 s and Rust 2.28 s; these are build observations, not repeated measurements.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../docs/assets/benchmark-cpu-mono-dark.svg">
  <img src="../docs/assets/benchmark-cpu-mono-light.svg" alt="CPU time across three matched long workloads">
</picture>

| Baseline long workload | Original community (s) | Prior stack (s) | Scalar (s) | Inline (s) | Rust (s) |
|---|---:|---:|---:|---:|---:|
| Invoice | 11.59382 | 10.31436 | 10.37876 | 10.38103 | 0.38866 |
| Access log | 15.57322 | 13.73812 | 13.74186 | 13.73402 | 0.45161 |
| Telemetry | 9.61446 | 8.26733 | 8.24252 | 8.24652 | 0.27436 |

Baseline validated 145/145 executions with 223,885 matching responses. The MIR experiment validated 116/116 executions with 179,108 matching responses. Those counts are aggregate across all variants in their respective experiment. Five validation/holdout sets per binary, five randomized large repeats and three long repetitions per workload. See the [per-run data](results/), including CPU, elapsed time, peak RSS, build details, output checksums, compiler/fixture manifest and dispersion (minimum, maximum, median absolute deviation). Validation compares all JSONL responses with expected outputs. The data export replaces local filesystem paths with placeholders and preserves all numerical observations, hashes and ordering. [Provenance and checksums](results/provenance.json).

## Reproduce the comparison

The source and fixtures are reproducible from the public [MIT-licensed benchmark project](https://github.com/Kian-hdr/agentic-coding-language-benchmark/tree/cd039604d5bc83a08f22417ce0760e19dcf8829b), which includes compressed inputs, the oracle, resource accounting and long-input generation. Build the exact compiler tree at each revision in [provenance](../docs/PROVENANCE.md), following its bootstrap or stage rebuild instructions. Place each compiler with its matching native facade under its own checkout's `build/` directory. The preview includes the measured each-crate/whole-program binary; use it with the matched source. A full compiler rebuild and benchmark can take considerable time and disk space. Make a deliberate decision before running it.

```bash
git clone https://github.com/Kian-hdr/agentic-coding-language-benchmark.git benchmark-inputs
git -C benchmark-inputs checkout cd039604d5bc83a08f22417ce0760e19dcf8829b
python3 benchmark-inputs/scripts/datasets.py --long --output "$PWD/fixtures"
cp benchmark-inputs/cohorts/rattle_2026_12_19/holdouts/deep_holdout{,.expected}.jsonl fixtures/
```

The matched worker is `benchmark-inputs/cohorts/rattle_2026_12_19/authoring/deep/maintenance/source/main.rt`, SHA-256 `e32e2ab13967c21190b5a183f978c967ce73fe98c11a125535fe0feb47f4275e`. The Rust comparison removes only `#![dialect(Rust)]` and uses `rustc +1.99.1 --edition=2024 -C opt-level=3 -C codegen-units=1 -C lto=thin`. The archived manifests pin all fixture hashes and compiler hashes. The constants in the pinned benchmark repo's long manifest establish request counts. Use the exact same fixtures and compare the manifest before timing.

From the Rattle macOS repository, with `STACK_PORT` and `MIR_PORT` set to the two isolated compiler roots:

```bash
python3 research/apple_silicon/benchmark.py \
  --port "stack=$STACK_PORT" --port "mir=$MIR_PORT" --port "whole=$MIR_PORT" \
  --build-option=mir=--no-fallback --build-option=whole=--no-fallback \
  --build-option=whole=--whole-program \
  --benchmark-repo "$PWD/benchmark-inputs" --fixtures "$PWD/fixtures" \
  --source "$PWD/benchmark-inputs/cohorts/rattle_2026_12_19/authoring/deep/maintenance/source/main.rt" \
  --output "$PWD/build/reproduction-mir"
```

For the historical baseline, use four `--port` arguments (`original`, `stack`, `scalar`, `inline`) and omit the MIR-specific options. See [harness CLI](../research/apple_silicon/README.md). Use `--large-reps` and `--long-reps` to deliberately reduce repeats for smaller trials. Keep serial measurement, avoid concurrent compiler jobs, and use a fresh output folder when configurations change. The harness verifies completed data and can resume a matching interrupted run. No performance credit is assigned to invalid records.

## Validate the published data without rebuilding

```bash
python3 benchmarks/verify_results.py
```

This lightweight check authenticates the published file bytes against the manifest, verifies run and response counts, compares the reported per-mode median CPU to the archived summaries, and recomputes geometric-mean ratios. It does not execute Rattle or prove source-to-machine equivalence.
