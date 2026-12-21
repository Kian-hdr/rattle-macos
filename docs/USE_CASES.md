# Capabilities and use cases

| Workflow | Current evidence and fit |
|---|---|
| Programming-language and compiler research | Direct ARM64 encoding, MIR analysis, explicit O3 rewrite experiments, symbol maps, source access and reproducible comparison. Strongest fit for this preview. |
| Formal methods education | AnTT lessons, proof and mutation fixtures, separate partial ARM64 ISA and MIR target models. Use the stated proof boundaries. |
| Data-processing experiments | Matched invoice, access-log and telemetry JSONL workers demonstrate repeatable CPU gains against the earlier port. Optimized Rust remains much faster in these workloads. |
| Native systems experiments | Darwin ABI and runtime adapters, imports and direct Mach-O output are available in the community backend. Validate individual features and target assumptions before relying on them. |
| Production high-assurance components | Native end-to-end verification, broad hardware qualification, self-host reproducibility and application-specific evidence are outstanding. |

Rattle supports Rust-like source syntax, crates, generic code, traits, MIR, contracts and AnTT proofs, with native compilation and interpretation workflows. See the [upstream language and toolchain docs](../rattle/README.md), [community port feature list](../rattle/bootstrap/macos/README.md), and [verification boundaries](VERIFICATION.md). The O3 Apple Silicon experiment excludes foreign-image builds from its optimized route, and compatibility of all floating-point, SIMD, atomic, thread, and FFI combinations has not been qualified. Only claim features exercised by the corresponding tests. There is no macOS-wide compatibility or production performance claim.
