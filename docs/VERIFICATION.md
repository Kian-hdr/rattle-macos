# Formal verification status

Rattle source-level contracts and the AnTT checker are substantial upstream research. Upstream's existing final theorem targets x86-64/Linux. The community native ARM64 emitter, signed Mach-O format and successful program execution are distinct from a machine-checked correspondence theorem for those exact bytes. The experimental optimized application path explicitly builds without proofs.

```mermaid
flowchart TD
    A["AnTT contracts and source / MIR"] --> B["MIR theorem and typing"]
    B --> X["Existing x86-64/Linux proof path"]
    A --> M["ARM64 macOS target: partial pure MIR fixture"]
    I["Partial instruction model: MOVZ, ADD immediate, RET"] --> N["Full ARM64 semantics and memory model — open"]
    M --> Q["Darwin ABI, host calls and loader refinement — open"]
    N --> Q
    Q --> Z["Exact final Mach-O machine-code theorem — open"]
```

| Evidence | Verified status at checkpoint |
|---|---|
| Initial ISA fixture | 25 declarations admitted, zero holes, mutated MOVZ byte rejected, independent assembler emitted `200580d200040091c0035fd6`, native fixture returned 42 |
| Canonical ARM64 MIR target | Six target declarations admitted; wrong page size rejected |
| Pure MIR program at ARM64 target | Twenty declarations admitted, wrong result rejected |
| Target metadata in proof snapshot | Provisional final metadata changes still require compilation and integration checks |
| O3 application validation | 116/116 runs, 179,108 matching responses; no theorem covers these unproved builds |
| Alpha.2 native execution | 104/104 matched worker runs, 582/582 differential cases, and byte-identical stage 2/stage 3 self-host; empirical qualification of unproved output |
| All supported native ARM64 generated code | Open, including exact image, ABI and macOS environment |

Evidence is under [`benchmarks/results/isa`](../benchmarks/results/isa/) and [`benchmarks/results/target`](../benchmarks/results/target/). The exact initial model is in [`research/apple_silicon/isa_model`](../research/apple_silicon/isa_model/). Run its documented `qualify.py` with the matching native AnTT and no cached proof state; check positive and mutated controls. The canonical target work and its `research/apple_silicon/target_model/qualify.py` are in the snapshot tag [`research/arm64-proof`](https://github.com/Kian-hdr/rattle-macos/tree/research/arm64-proof). The checked target milestone is `78d10fdea8b6d9680508d85bcbf61f9e4be6f33c`, with subsequent provisional metadata at `452ae3a8b6d29de1932b4bf1875eafaf88f46528`.

A complete native theorem must bind the selected target to all resolved options, layout, typing and theorem caches; model supported AArch64 instruction decode and effects including weak memory; model Darwin logical external interfaces and loader; compose verified MIR transformations, lowering, encoding, ABI, runtime and exact Mach-O bytes. Reject unsupported paths and false claims. Preserve explicit processor, OS, library and toolchain assumptions. Useful primary references are [Arm Sail](https://github.com/rems-project/sail-arm), [Apple ARM64 ABI](https://developer.apple.com/documentation/xcode/writing-arm64-code-for-apple-platforms), and the [upstream threat model](../rattle/docs/THREAT_MODEL.md).
