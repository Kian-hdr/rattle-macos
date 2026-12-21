# ARM64/Darwin ISA feasibility model

This initial AnTT model covers the 64-bit MOVZ, unshifted ADD immediate and RET through LR instruction encodings. It distinguishes XZR and SP when register 31 has different architectural meanings, and uses modular 64-bit results. It starts from exact little-endian instruction bytes and establishes the decoded operations and their modeled normal effects. The fixture assumes valid 64-bit register values, aligned executable instruction addresses and a valid aligned return target, with no instruction-fetch fault. It does not model exceptions, memory or platform effects yet. This is a first instruction-family exercise only. The module does not establish refinement for Rattle's generated Mach-O executable.

Reference semantics: [Arm's ASL-derived Sail model](https://github.com/rems-project/sail-arm) and the Darwin [ARM64 ABI](https://developer.apple.com/documentation/xcode/writing-arm64-code-for-apple-platforms). Independently compare supported instruction encodings and effects to the reference architecture and native hardware. The model's correspondence to real hardware must be documented explicitly.

Run with a matching AnTT kernel and fresh proof state:

```bash
cd research/apple_silicon/isa_model
antt check --no-cache src
```

On native Apple Silicon, run the independent assembler and execution fixture together with the negative instruction-byte check:

```bash
python3 research/apple_silicon/isa_model/qualify.py --antt /path/to/antt --output build/isa_qualification
```

The separate Clang assembler must emit exactly the 12 bytes decoded by the model, and the linked native fixture must return 42. Changing the encoded MOVZ immediate from 41 to 42 while retaining the original theorem must be rejected by AnTT. This validates the first instruction-family fixture, with the model's stated limitations.

The next proof milestones are a target-sensitive MIR and verdict model, full emitted instruction decoding and semantics, checked per-function code generation and call/return/memory management, exact Mach-O bytes with relocation and loader layout, a modeled Darwin runtime and weak-memory concurrency, and a composed refinement theorem. A valid proof requires all supported machine operations, not just the arithmetic fixture. Cross-language model reuse needs a checked correspondence if it is relied on as proof evidence.
