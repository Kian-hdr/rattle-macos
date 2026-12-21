# Research continuation

The preview intentionally preserves the current state. Start from the exact revision and public checkpoint ref in [provenance](PROVENANCE.md). The following are independent contribution opportunities, with tests on a suitable isolated machine.

| Priority | Work | Starting point | Acceptance |
|---|---|---|---|
| 1 | Carry ARM64 target identity through compiler and theorem caches | `research/arm64-proof`, resolver `BuildTarget`, output driver, verdict target, `typed_with` and input hashes | Compile provisional metadata, select correct target, reject stale/mismatched target caches, keep x86 behavior |
| 2 | Model Darwin logical interfaces, ABI and loader | ARM64 target snapshot, `runtime.rt`, `darwin.rt`, `Target.antt` | Explicit contracts, negative controls and correspondence for supported native operations |
| 3 | Expand ARM64 instruction and memory model | `research/apple_silicon/isa_model` and Arm reference | Decode/effect conformance per emitted family, including memory and atomic assumptions |
| 4 | Compose exact native refinement | target, runtime and instruction model | Machine-checked theorem for all supported output, exact bytes and explicit external assumptions |
| 5 | Requalify self-hosting | `research/arm64_optimizer/README.md` and measured compiler revision | Repeatable byte-identical stage comparison or explained discrepancy and validated tests |
| 6 | Complete optimized application profile | `research/apple_silicon/profile_collect.py` and image-bound maps | Adequate nonempty sample with matched outputs, all samples accounted for; current post-MIR attempt yielded no valid call tree |
| 7 | Reduce remaining instructions and memory overhead | Measured profile, ARM64 emitter, independent scalar/inlining snapshot | Preserve correctness; compare per-crate/whole scope, sizes, CPU, elapsed and RSS; only retain measured improvements |
| 8 | Qualify compatibility and full features | macOS 26 and 27, M-series devices and feature matrix | Clean installs, functionality tests, reproducible comparison and proof evidence on the actual devices |

The stable release requires end-to-end ARM64 proof and compatibility qualification. The experimental preview is a starting point for collaborative work. Avoid making new performance or verification claims without the corresponding data.
