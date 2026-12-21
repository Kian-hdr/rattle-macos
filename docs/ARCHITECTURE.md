# Compiler architecture and memory

Rattle separates source checking from intermediate representation (MIR), proof work, and native machine-code generation. The direct Apple Silicon path reuses Rattle's frontend and MIR and implements an AArch64 encoder, loader-facing image, and Darwin runtime adapters in Rattle itself. [Upstream language guide](../rattle/README.md) · [Community bootstrap guide](../rattle/bootstrap/macos/README.md).

## Compiler stages

```mermaid
flowchart TD
    src["Crates, .rt files and dependency interfaces"] --> resolve["Resolve names and check types"]
    resolve --> mir["MIR bodies and codegen interfaces"]
    mir --> sel{"arm64-macos + O3?"}
    sel -->|No| lower["Native ARM64 lowering"]
    sel -->|Yes| rewrites["rewrites::run — per-crate or whole-program"]
    rewrites --> apply["optimize::apply"]
    apply --> checked{"Rewrite admitted?"}
    checked -->|Yes| lower
    checked -->|No + fallback allowed| lower
    checked -->|No + no-fallback| err["Reported build error"]
    lower --> buf["CodeBuf: instructions, label fixups, frame facts"]
    buf --> image["Mach-O text, data, imports, code signature"]
    image --> map["Optional SHA-256-bound symbol map"]
    image --> native["Native Darwin executable"]
```

The entry point is [write_executable](../rattle/compiler/cli/rattle/src/build/whole.rt) and the optimizer integration lives in [backend/build](../rattle/compiler/backend/build/src/lib.rt). Ordinary ARM64 builds lower input MIR directly. On O3 the experiment invokes existing upstream rewrites and applies them, retaining declarations and eligible instances. It excludes foreign-image builds from this path, avoids exposed function copy forms that native descriptors cannot handle, and preserves atomics. The user sees whether the optimizer applied or fell back. The strict benchmark invoked `--no-fallback`.

The each-crate mode reported 15,486 changed or instance entries and zero misses. Whole-program reported 15,089 and zero misses. Image-bound maps had 227 and 200 spans respectively, versus 1,604 on the prior worker. Slice length, bounds-check, split-at and parser parse functions were absent as standalone functions in the optimized map, consistent with rewriting and inlining. Map output does not itself prove semantics. See [benchmarks](../benchmarks/README.md).

## Stack frame and register use

The established stack optimizer uses fixed frame geometry. [CodeBuf](../rattle/compiler/backend/arm64/src/buf.rt) records frame size and a bounded cache of register facts keyed by exact offset and access width. The [emitter](../rattle/compiler/backend/arm64/src/emit.rt) models local stack homes as positive depth below FP. SP is fixed throughout the reachable function body until return. A slot at `FP - depth` can use unsigned scaled SP-relative addressing when width/alignment/range conditions hold. For example, a **didactic** 512-byte frame and an 8-byte slot at `FP - 320` correspond to `SP + 192` (scaled immediate 24).

```mermaid
flowchart TD
    high["Higher addresses"] --> caller["Caller frame and saved FP/LR"]
    caller --> fp["FP / x29, frame origin"]
    fp --> local["Representative 8-byte local: FP − 320"]
    local --> sp["SP = FP − 512"]
    sp --> low["Lower addresses; stack grows down"]
    fp -. "negative FP offset" .-> local
    sp -. "positive scaled offset +192" .-> local
```

The previous handling of large negative offsets may materialize an address in reserved scratch register X15 before loading. The stack optimization rebases the same slot relative to SP when the conditions hold. It does not change the slot's physical location.

```mermaid
flowchart LR
    subgraph Before["Large frame access before stack optimization"]
      A["FP − depth"] --> B["Materialize address in X15"] --> C["Load memory into working register"]
    end
    subgraph After["Same address after SP rebasing"]
      D["SP + frame_bytes − depth"] --> E["Scaled load into working register"]
    end
```

Frame-cache forwarding uses an exact-width register fact only when still valid. Registers and facts are invalidated on relevant overwrites, control flow or unknown memory effects. Width-aware zero extension preserves narrow load semantics. The main candidate retains this stack optimizer and applies MIR rewrites upstream, so many unnecessary intermediate operations or standalone calls can be eliminated before the backend assigns homes.

The ARM64 emitter also keeps eligible word locals in callee-saved registers X19–X25 for mixed functions. [The allocator](../rattle/compiler/backend/arm64/src/scalar_alloc.rt) scores Copy uses, weights loops, and leaves the coroutine resume tag in memory. Address-taken values in this backend are already pointer locals, so a word home can stay in a register across calls. Each allocated local still has a stack home. Stores update the register only; a memory reader spills that register to the home first. An unallocated word store still writes its stack home and also parks a copy in X5, X6, or X7, so a later reload in the same straight-line region can reuse that register. Save slots sit below the measured frame, including the aligned temporary slots used for non-word constant arguments. Direct calls and jumps use `BL` and `B` when the target is a known item; indirect calls still load X16 and use `BLR`. Immediate selection prefers `ADD`/`SUB` immediate forms, AArch64 logical immediates, and the shorter of `MOVZ`/`MOVK` and `MOVN`/`MOVK`. These paths are part of the experimental unproved backend.

```mermaid
flowchart LR
    subgraph Prior["Representative value without forwarding"]
      R1["Register xN"] --> S1["Store to frame slot"] --> L1["Reload same slot"] --> U1["Consumer"]
    end
    subgraph Forward["Exact cached frame fact"]
      R2["Register xN"] --> S2["Store to frame slot"]
      R2 --> F2["Width-aware register copy / reuse"] --> U2["Consumer"]
    end
```

This is an explanatory memory diagram for the `known_frame_access`, `frame_scaled_offset`, `cached_frame_register`, load and store paths. It is not a measured register-pressure trace or an assertion that all stores vanish. The historical alternative [scalar and inlining snapshot](https://github.com/Kian-hdr/rattle-macos/tree/research/scalar-inline) remains a separate whole-function and leaf-inlining experiment; the mixed-function allocator above does not merge that inlining variant.

The alpha.2 selected compiler initializes eligible incoming parameter homes directly, pairs adjacent callee-save stack slots when the address encodes exactly, and recognizes the repeated bit-run form of logical immediates. The narrow signed comparison and scalar selection paths have additional differential checks. General X5–X7 local allocation was rejected after measuring spill pressure. See [alpha.2 measurements](../benchmarks/README.md#alpha2-native-m5-continuation).

## Native image and runtime

```mermaid
flowchart TD
    P["Mach-O __PAGEZERO: inaccessible guard"] --> T["__TEXT: header, code, constants, entry and dylib commands"]
    T --> D["__DATA: GOT, initialized data, BSS, TLS/tables"]
    D --> L["__LINKEDIT: dyld fixups, metadata, signature"]
    T --> DY["dyld and libSystem.B.dylib"]
    D --> DY
    DY --> R["Darwin ABI, runtime calls and external effects"]
```

See [macho.rt](../rattle/compiler/backend/arm64/src/macho.rt), [darwin.rt](../rattle/compiler/backend/arm64/src/darwin.rt), [runtime.rt](../rattle/compiler/backend/arm64/src/runtime.rt), and [arm64.rt](../rattle/compiler/backend/arm64/src/arm64.rt). The community backend implements AArch64 encodings, a 16 KiB-oriented image, dyld chained fixups and an ad-hoc code signature. It uses x0–x7 for working/argument registers, x8 for indirect return, x15 for internal offsets, x16 for call/jump targets, x26–x29 for TLS, image base, stack limit and frame pointer, and x30 as LR. Complete conformance to Darwin runtime operations, weak memory, and the loader remains an explicit verification task. The native AnTT facade is a separate library used by the compiler. See [verification](VERIFICATION.md).
