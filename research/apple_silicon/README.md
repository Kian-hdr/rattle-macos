# Apple Silicon benchmark research

This folder contains the additive application baseline harness for the Apple Silicon release investigation. It reuses the pinned benchmark repository's JSONL oracle and process CPU/RSS accounting and the earlier native worker builder. The worker source and fixture bytes are unchanged. Every variant builds the same source, with only the Rattle dialect header removed for Rust. These application builds are unproved, and their timing must be distinguished from verified kernels.

For an isolated run, provide the available native port roots (each must contain `build/rattle`) and the pinned fixture and source paths:

```bash
python3 research/apple_silicon/benchmark.py \
  --port original=/path/to/community-port \
  --port stack=/path/to/stack-optimizer \
  --port scalar=/path/to/scalar-allocator \
  --port inline=/path/to/inline-optimizer \
  --benchmark-repo /path/to/pinned-benchmark \
  --fixtures /path/to/fixtures \
  --source /path/to/main.rt \
  --output build/baseline \
  --rustc /path/to/rustc
```

The default plan builds each of the four Rattle variants, plus same-source Rust 1.99.1 at O3 with thin LTO, then checks five validation fixtures per binary and runs three workloads over five randomized large repetitions and three long repetitions. That is 145 validated executions when using four Rattle variants. Update repetition counts explicitly when using a smaller experiment. The manifest pins source, fixture, reference compiler, benchmark revision, OS, CPU and compiler hashes. Each completed build and run is recorded atomically. An interrupted run can be resumed with the same arguments and output path, provided the manifest and binary hashes match and every completed run passed. Use a new output path if changing the experiment.

The optional `--usage-guard-project` selects a registered local usage guard. It reads the local project gate before each build and benchmark unit and stops admission if it is held or unavailable. It does not query the provider or schedule usage polling. Omit the option in unrelated environments.

Report median, minimum, maximum and median absolute deviation for CPU seconds, elapsed seconds and peak RSS across valid runs. Preserve raw observations and output checksums, and describe hardware/thermal/load limitations. The exact compiler variant and comparison mode must accompany every performance claim.
