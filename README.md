<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/rattle-wordmark-mono-dark.svg">
    <img src="docs/assets/rattle-wordmark-mono-light.svg" width="640" alt="Rattle for macOS">
  </picture>
</p>
<p align="center">Native ARM64 compiler research for Apple Silicon.</p>
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/rattle-macos-dark.png">
    <img src="docs/assets/rattle-macos-light.png" width="128" height="128" alt="Rattle for macOS — monochrome icon rendered by Apple Icon Composer">
  </picture>
</p>
<p align="center"><a href="https://github.com/Kian-hdr/rattle-macos/releases/download/v0.1.0-alpha.2/rattle-macos-v0.1.0-alpha.2-arm64.tar.gz"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/downloads/download-macos-mono-dark.svg">
    <img src="docs/assets/downloads/download-macos-mono-light.svg" width="240" height="48" alt="Download for macOS">
  </picture></a></p>
<p align="center"><a href="https://github.com/Kian-hdr/rattle-macos/releases/tag/v0.1.0-alpha.2">v0.1.0-alpha.2 experimental preview</a> · ARM64 CLI archive · Apache-2.0</p>
<p align="center"><a href="https://github.com/anthropics/rattle">Original Rattle by Anthropic</a> · <a href="https://github.com/xymoxy/rattle">Community macOS base</a></p>
<p align="center"><a href="docs/INSTALL.md">Install</a> · <a href="benchmarks/README.md">Performance</a> · <a href="docs/ARCHITECTURE.md">Architecture</a> · <a href="docs/VERIFICATION.md">Verification</a> · <a href="CONTRIBUTING.md">Contribute</a></p>

## Overview

Rattle is a Rust-like research language designed around formal specifications and proofs. Its source language supports contracts checked with the AnTT proof assistant, and its compiler uses an intermediate representation called MIR. The upstream research investigates correctness all the way down to executable machine bytes. Learn more from [Anthropic's Rattle repository](https://github.com/anthropics/rattle) and the [original language documentation](rattle/README.md).

**Rattle for macOS** is an independent continuation of the [community Apple Silicon port](https://github.com/xymoxy/rattle). It brings native ARM64 Mach-O compilation to macOS and experiments with applying Rattle's existing MIR rewrites before native ARM64 lowering. The source, benchmark observations, partial formal models, and reproducible research checkpoints are published so developers can understand and extend the work.

| Capability | Preview status |
|---|---|
| Native Apple Silicon compilation | Emits an ARM64 Mach-O executable directly, including an ad-hoc code signature. Alpha.2 passed a byte-identical stage 2/stage 3 self-host on Apple M5. |
| MIR optimization | Experimental `-O3` each-crate and `--whole-program` modes. Use `--no-fallback` to require the optimized path. |
| Compiler introspection | `--arm64-map` emits an image-bound symbol map for identifying emitted code and profiling. |
| Formal models | Initial ARM64 instruction and pure MIR target proof fixtures were checked, including negative controls. |
| macOS compatibility | Preview tested on Apple M5, macOS 27.2.1. Broader Apple Silicon and macOS 26 qualification remain open. |

> [!IMPORTANT]
> This is a research preview. The measured application builds use the unproved compilation path. Complete machine-code verification for emitted ARM64 Mach-O programs, Darwin interfaces, and the optimized pipeline remains an open research task. The existing self-hosted compiler artifact has an ad-hoc signature and is not Developer ID notarized. See the [verification boundaries](docs/VERIFICATION.md) and [installation requirements](docs/INSTALL.md).

## Upstream and related repositories

This port preserves the public source history of the original language and the community macOS implementation. The following links give the primary sources and useful context for further research.

| Repository | Relationship to this project |
|---|---|
| [anthropics/rattle](https://github.com/anthropics/rattle) | Original Rattle language and formal-verification research by Anthropic. |
| [Rattle compiler and language](https://github.com/anthropics/rattle/tree/main/rattle) | Compiler, program logic, standard library and examples in the original repository. |
| [AnTT](https://github.com/anthropics/rattle/tree/main/antt) | Original proof assistant for contracts and proofs. |
| [x86 and Linux model](https://github.com/anthropics/rattle/tree/main/x86-model) | Original formal processor and host model. |
| [xymoxy/rattle](https://github.com/xymoxy/rattle) | Direct upstream community Apple Silicon port on which our experiments build. |
| [Agentic Coding Language Benchmark](https://github.com/Kian-hdr/agentic-coding-language-benchmark/tree/cd039604d5bc83a08f22417ce0760e19dcf8829b) | Pinned public workload source, fixtures and measurement harness used here. |

Other independent efforts are worth following: [punnerud/rattle-macos](https://github.com/punnerud/rattle-macos) and [roscopeco/rattle (LLVM-based macOS port)](https://github.com/roscopeco/rattle/tree/macos-arm64/port-macos). See the [upstream macOS discussion](https://github.com/anthropics/rattle/issues/48) for wider context. These projects pursue their own implementations; they are not benchmark baselines for this release.

## Performance on Apple Silicon

The alpha.2 compiler was built and measured natively on Apple M5, macOS 27.2.1. On the pinned worker and three long workloads, its geometric-mean CPU speedup was **1.081× over the latest contributed ARM64 revision** and **1.036× over the preceding register-allocation baseline**.

| Long workload | Register baseline | Caller-saved trial | Alpha.2 | Rust O3 |
|---|---:|---:|---:|---:|
| Invoice | 2.639 s | 2.937 s | 2.563 s | 0.426 s |
| Access log | 3.473 s | 3.326 s | 3.153 s | 0.488 s |
| Telemetry | 2.252 s | 2.400 s | 2.300 s | 0.287 s |

These are median process CPU times from five matched long repetitions. The comparison passed 104/104 matched runs across all four workers, and the alpha.2 compiler passed 582/582 additional differential cases. A fresh 210-crate stage 2 and stage 3 self-host produced byte-identical, ad-hoc-signed ARM64 compilers. The workload still consumes 6.779× the CPU time of same-source Rust O3, and telemetry was slightly slower than the preceding baseline. The new logical-immediate encoder reduced median build CPU from 32.41 s to 31.76 s while emitting identical worker bytes. Full native machine-code proof remains open.

[Alpha.2 benchmark evidence and reproduction](benchmarks/README.md#alpha2-native-m5-continuation).

### Earlier alpha.1 comparison

**3.90× geometric-mean CPU speedup** was measured across three long, matched application workloads against our previous stack-optimized Rattle variant. Whole-program MIR optimization achieved 3.89×. The experiment validated 116/116 executions with 179,108 matching responses; the earlier baseline suite validated 145/145 with 223,885 matching responses.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/benchmark-cpu-mono-dark.svg">
  <img src="docs/assets/benchmark-cpu-mono-light.svg" alt="Application CPU time on Apple M5 versus the prior stack optimizer and Rust. Each-crate MIR achieved 3.90 times speedup across three long workloads.">
</picture>

| Long workload | Prior stack | MIR each-crate | MIR whole | Rust O3 | Speedup |
|---|---:|---:|---:|---:|---:|
| Invoice | 10.97 s | 2.75 s | 2.77 s | 0.42 s | 3.99× |
| Access log | 14.70 s | 3.52 s | 3.46 s | 0.48 s | 4.18× |
| Telemetry | 8.72 s | 2.45 s | 2.50 s | 0.30 s | 3.56× |

These are median process CPU seconds from three long repetitions on one Apple M5 host running macOS 27.2.1. The candidate worker grew from 641,616 to 805,776 bytes (+25.6%). One build observation increased from 12.56 to 20.26 seconds. The per-crate optimized worker consumed 7.30× the geometric-mean CPU time of the same-source Rust worker. Comparative measurements apply to these unproved workloads and these exact compiler revisions.

The [benchmark report](benchmarks/README.md) includes the full test methodology, earlier variants, raw observations, medians, fixture provenance, machine-readable results, and reproduction commands. Confirm the published data independently without building the toolchain:

```bash
python3 benchmarks/verify_results.py
```

## Install and run

Use an Apple Silicon Mac with Git and Python 3.10 or newer. The release archive contains the compiler and its matching AnTT dynamic library. Retrieve the matching source and verify the archive checksum before extraction.

```bash
git clone --branch v0.1.0-alpha.2 https://github.com/Kian-hdr/rattle-macos.git
cd rattle-macos
mkdir -p build
curl -fLO https://github.com/Kian-hdr/rattle-macos/releases/download/v0.1.0-alpha.2/rattle-macos-v0.1.0-alpha.2-arm64.tar.gz
curl -fLO https://github.com/Kian-hdr/rattle-macos/releases/download/v0.1.0-alpha.2/SHA256SUMS.txt
shasum -a 256 -c SHA256SUMS.txt
tar -xzf rattle-macos-v0.1.0-alpha.2-arm64.tar.gz -C build
./build/rattle --help
```

Compile and run the bundled example through the experimental O3 route:

```bash
RATTLE_PORT_ROOT="$PWD" RATTLE_BIN="$PWD/build/rattle" \
  ./research/arm64_optimizer/build-worker.sh \
  rattle/tests/programs/hello/src/main.rt build/hello --no-fallback
./build/hello
```

Expected output: `hello`. Add `--whole-program` for the alternative optimizer scope, or `--arm64-map build/hello.map.tsv` to obtain the image-bound map. For the native community bootstrap and full source build, follow [installation](docs/INSTALL.md) and the [bootstrap guide](rattle/bootstrap/macos/README.md). Building the entire compiler or reproducing the full benchmark suite can take substantial time and disk space.

## Compiler architecture

```mermaid
flowchart TD
    A["Rattle source (.rt)"] --> B["Resolve, type check, lower to MIR"]
    B --> C["Experimental O3 MIR rewrites"]
    B --> D["Default ARM64 lowering"]
    C --> E["Apply rewrites and lower"]
    E --> F["ARM64 instruction encoding"]
    D --> F
    F --> G["Mach-O image and ad-hoc signature"]
    G --> H["Darwin loader and libSystem"]
    B --> I["AnTT contracts and MIR theorem"]
    I -. "native refinement open" .-> G
```

The experimental optimizer invokes the upstream rewrite machinery before the native backend emits instructions. The previous stack optimization also uses fixed frame geometry and a conservative cache of exact-width frame values. In a representative 512-byte frame, a slot originally addressed as `FP - 320` can be accessed at `SP + 192` when the instruction's alignment and range conditions are satisfied.

```mermaid
flowchart LR
    A["FP − depth"] --> B["Materialize address"] --> C["Load slot"]
    D["SP + frame size − depth"] --> E["Scaled load"]
```

Both paths address the same memory slot. The main optimized compiler retains the stack optimization while applying MIR rewrites before lowering. The separate scalar-allocation and bounded-inlining experiments are available as research snapshots. Read the [architecture guide](docs/ARCHITECTURE.md) for instruction encoding, register use, memory diagrams, native image layout and ABI assumptions.

## Verification and research

Rattle's upstream proof work targets x86-64/Linux. The Apple Silicon path needs a corresponding ARM64/Darwin theorem binding the final Mach-O bytes to source/MIR semantics. This preview includes an initial exact-byte ARM64 instruction fixture for MOVZ, ADD immediate, and RET, a partial canonical ARM64 MIR target, and positive and negative proof-check observations. No complete theorem has yet been established for the generated Apple Silicon executable.

| Research checkpoint | Content |
|---|---|
| [Optimizer checkpoint](https://github.com/Kian-hdr/rattle-macos/tree/research/optimizer) | Published experiment and provisional profiling script |
| [Scalar allocator](https://github.com/Kian-hdr/rattle-macos/tree/research/scalar) | Separate historical register-allocation snapshot |
| [Scalar allocation and inlining](https://github.com/Kian-hdr/rattle-macos/tree/research/scalar-inline) | Separate combined experiment |
| [ARM64 proof snapshot](https://github.com/Kian-hdr/rattle-macos/tree/research/arm64-proof) | Checked ARM64 target milestone and provisional metadata |

The latter three checkpoint refs are immutable public snapshot tags. To continue from one, create a new development branch in your own checkout:

```bash
git fetch --tags
git switch -c my-arm64-proof-work refs/tags/research/arm64-proof
```

The [research roadmap](docs/ROADMAP.md) and [open issues](https://github.com/Kian-hdr/rattle-macos/issues) cover target propagation, Darwin interfaces, instruction semantics, exact machine-code refinement, self-hosting, profiling, optimization and wider device qualification. This preview is especially suited to compiler researchers, formal-methods learners, and developers experimenting with structured data workloads. [Capabilities and use cases](docs/USE_CASES.md).

## Documentation and contribution

| Guide | What it covers |
|---|---|
| [Install and build](docs/INSTALL.md) | Binary download, requirements, source build and quick start |
| [Architecture](docs/ARCHITECTURE.md) | Compiler pipeline, MIR, ARM64, stack frames, registers and Mach-O |
| [Verification](docs/VERIFICATION.md) | Checked models, proof assumptions and open native refinement |
| [Benchmarks](benchmarks/README.md) | Reproducible methods, archived raw data, and metrics |
| [Source provenance](docs/PROVENANCE.md) | Exact compiler commits, upstream ancestry, binary hashes and licenses |
| [Use cases](docs/USE_CASES.md) | Current research applications and limits |
| [Contributing](CONTRIBUTING.md) | Isolated changes, tests, disclosure of verification scope |
| [Starter prompts](docs/STARTER_PROMPTS.md) | Practical ways for developers and agents to explore the port |
| [AGENTS.md](AGENTS.md) and [llms.txt](llms.txt) | Machine-readable navigation for coding and research agents |
| [Upstream README](UPSTREAM_README.md) | Original language documentation and acknowledgments |

## License and attribution

[Apache License 2.0](LICENSE) for the upstream project and eligible original contributions. See [NOTICE](NOTICE) and [third-party source provenance](docs/PROVENANCE.md). Commercial use, research, education and development are permitted under the applicable terms. This independent research project preserves the contributions and attribution of Anthropic and the community macOS port. The grayscale rattlesnake artwork is original to this port. The editable [Apple Icon Composer project](docs/assets/Rattle.icon/) and [rendering notes](docs/assets/README.md) accompany the light and dark macOS exports.

Apple Silicon optimization research and publication by Kian Konrad.
