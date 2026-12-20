# Scalar register allocation and bounded inlining experiments

The comparison baseline is the prior locally qualified ARM64 frame optimizer, revision `7e0a54cfa017f5152ff308355de85a146f8e31f3`. Preserve that compiler. Separate native compiler stages make register allocation and inlining independently measurable.

## Stage A: conservative scalar register allocation

For a function to be eligible, all parameters, referenced locals and result must have concrete primitive scalar integer/boolean types (unit remains unallocated). Dormant compiler scratch locals are excluded from allocation and do not prevent admission; the function must enter normally without generics; and all MIR statements must be explicitly supported scalar value operations, ordinary direct non-generic calls, and structured control flow. Address-of, indirect memory, aggregate, vector, indirect calls, coroutine storage and unknown statements reject the entire function for allocation. This preserves the existing stack codegen for unsupported cases. Loop-weighted use counts select at most seven hot locals for a distinct callee-saved ARM64 GPR (X19–X25). Other locals remain spilled in their previous stack homes. The selected registers, not their dormant stack homes, hold canonical values. At scalar writes narrow values are zero-extended; the prologue saves and initializes as needed, and every returning path restores the incoming callee-saved registers from disjoint frame slots. The normal Rattle word-return ABI and direct-call argument path are unchanged.

The model under `model/` verifies abstract local-to-location consistency, injectivity side conditions, register restoration and narrow normalization. The distinct-location mutation deliberately fails. This is a checked mathematical model of the allocation obligations, not an end-to-end proof of the native code emitter. The existing Rattle MIR theorem and contract checker are unchanged and replayed on each stage.

`fixtures/scalar_pressure.rt` is a common plain Rattle/Rust source (the standalone Rust version removes the Rattle-only `#[unconfined]` annotation). It exercises narrow scalar values, nested calls, more than six scalar arguments, hot loops and branch joins. The prior frame stress fixture and authorization/decimal proofs also serve as differential and proof regression controls.

## Stage B: bounded leaf inlining

The native backend identifies direct, concrete, scalar leaf functions with up to six supported straight-line assignments and no side effects. Its simple identity and one-assignment forms substitute the exact caller arguments into the existing emitter. Longer admitted bodies remap initialized operands into disjoint scalar scratch homes in the caller's existing frame. Unused trailing compiler scratch locals are excluded from the bounded plan. Calls outside this subset follow the existing ABI path. The MIR checker, theorem generation and verdict route remain unchanged.

The model under `inline_model/` checks abstract substitution and temporary-home obligations. The `inline_model_mutation/` variant changes the argument substitution and must be rejected. The models cover mathematical obligations of the transformations. Complete machine-level ARM64 emitter verification remains open.

## Reproduction

- `check_scalar.py` and `../arm64_optimizer/check_fixture.py` compare 70 fixed input seeds with optimized Rust.
- `../arm64_optimizer/check_assurance.py` replays existing theorem/verdict, model, deliberate mutation and native checks with each compiler.
- `verified_pressure/` contains a matched arithmetic workload featuring repeated scalar parameter reads. Generate a genuine theorem and native verdict with `prove.py --port PORT --output DIR`; repeat with `--mutation` to require rejection. The standalone Rust source removes Rattle's annotations and wraps its `u8` main result in a process exit code.
- `../arm64_optimizer/benchmark.py --regalloc-port STAGE_A` adds the separately built allocator compiler to the existing worker measurements. `../arm64_optimizer/time_verified.py --regalloc-proof STAGE_A_PROOF --pressure NAME=PATH` adds Stage A and the pressure executables to the existing sequential verified-kernel measurement.
