<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.svg">
    <img src="docs/assets/banner-light.svg" width="960" alt="Rattle for macOS — Native ARM64 compiler research">
  </picture>
</p>
<p align="center"><img src="docs/assets/rattle-icon.svg" width="96" height="96" alt="Rattle macOS research project icon"></p>
<p align="center"><a href="https://github.com/Kian-hdr/rattle-macos/releases/download/v0.1.0-alpha.1/rattle-macos-v0.1.0-alpha.1-arm64.tar.gz"><img src="docs/assets/downloads/macos-download.svg" width="240" height="48" alt="Download for macOS"></a></p>
<p align="center"><a href="https://github.com/Kian-hdr/rattle-macos/releases/tag/v0.1.0-alpha.1">Experimental v0.1.0-alpha.1</a> · ARM64 command-line archive · Tested on Apple M5, macOS 27.2.1</p>
<p align="center"><a href="docs/INSTALL.md">Install and run</a> · <a href="benchmarks/README.md">Benchmarks</a> · <a href="docs/ARCHITECTURE.md">Architecture</a> · <a href="CONTRIBUTING.md">Contribute</a></p>

## A native experimental Rattle compiler for Apple Silicon

Rattle is a Rust-like research programming language with contracts and proofs written in the AnTT proof assistant. This independent port builds on [Anthropic Rattle](https://github.com/anthropics/rattle) and the [community macOS port](https://github.com/xymoxy/rattle). It directly emits native ARM64 Mach-O programs and experiments with reuse of upstream MIR optimization for the Apple Silicon backend.

> [!IMPORTANT]
> Research preview. Application measurements use unproved builds. Partial ARM64 instruction and MIR target proofs have been checked, and the end-to-end theorem for emitted ARM64 machine code and Darwin interfaces is still open. macOS 26 and broader Apple Silicon qualification are future work. See [verification status](docs/VERIFICATION.md).

## Performance

**3.90× geometric-mean CPU speedup** over our previous stack-optimized Rattle variant, across three long matched application workloads. The each-crate MIR experiment passed **116/116** executions across the comparison suite, with 179,108 matching responses. Whole-program mode achieved 3.89×. Results are from one Apple M5 host.

![Long-run CPU time comparison for prior stack optimization, per-crate and whole-program MIR, and Rust](docs/assets/benchmark_cpu.svg)

| Long workload | Prior stack CPU | MIR each-crate CPU | Speedup |
|---|---:|---:|---:|
| Invoice | 10.97 s | 2.75 s | 3.99× |
| Access log | 14.70 s | 3.52 s | 4.18× |
| Telemetry | 8.72 s | 2.45 s | 3.56× |

The optimized worker is 25.6% larger, one observed build increased from 12.56 to 20.26 seconds, and its geometric-mean CPU time remains 7.30× the same-source optimized Rust worker. [Full data, methods and reproducibility](benchmarks/README.md).

## Quick start

Clone the source at the experimental release tag and unpack the matching CLI archive into the checkout's `build/` directory, following [installation instructions](docs/INSTALL.md). Run the bundled compiler and build a small program using the checked experiment's explicit O3 path.

```bash
./build/rattle --help
RATTLE_PORT_ROOT="$PWD" RATTLE_BIN="$PWD/build/rattle" \
  ./research/arm64_optimizer/build-worker.sh \
  rattle/tests/programs/hello/src/main.rt build/hello --no-fallback
./build/hello
```

Expected output is `hello`. A Darwin native proof is not implied by compiling or running this example.

## How it works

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

Explore the [compiler pipeline, Mach-O layout, stack memory and register use](docs/ARCHITECTURE.md), [formal models and proof boundaries](docs/VERIFICATION.md), and [capabilities and use cases](docs/USE_CASES.md).

## Continue the research

Start with [CONTRIBUTING.md](CONTRIBUTING.md), the [research roadmap](docs/ROADMAP.md), the [open issues](https://github.com/Kian-hdr/rattle-macos/issues) and the [agent entry point](AGENTS.md). The prior scalar-register and bounded-inlining experiments and the incomplete native target proof branch are accessible separately. The measured compiler snapshot is retained independently of documentation changes.

- [Source and build provenance](docs/PROVENANCE.md)
- [Benchmark data and reproducibility](benchmarks/README.md)
- [Starter prompts for agents and developers](docs/STARTER_PROMPTS.md)
- [Original upstream README and acknowledgments](UPSTREAM_README.md)

## License

[Apache License 2.0](LICENSE) for the upstream project and eligible original contributions. See [NOTICE](NOTICE) and the [third-party and source provenance](docs/PROVENANCE.md). Commercial use, research, education and development are all permitted under the applicable terms. Upstream and community authors retain their attribution.

Apple Silicon optimization research and publication by Kian Konrad.
