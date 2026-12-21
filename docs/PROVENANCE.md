# Source, license and release provenance

The repository preserves the public Git ancestry of [Anthropic Rattle](https://github.com/anthropics/rattle) and the [xymoxy community macOS port](https://github.com/xymoxy/rattle). It is an independent continuation of the earlier community revision; later upstream/community changes have not been compared or merged into this experiment. The source remains Apache-2.0 with inherited third-party terms. Retain [NOTICE](../NOTICE), [Rattle notices](../rattle/NOTICE), [AnTT notices](../antt/NOTICE.md) and all other nested notices when redistributing applicable code. Public benchmark source and inputs from the [agentic coding benchmark](https://github.com/Kian-hdr/agentic-coding-language-benchmark/tree/cd039604d5bc83a08f22417ce0760e19dcf8829b) are under that project's MIT terms. They are referenced by immutable Git revision.

| Revision | Role |
|---|---|
| `6256fe28c2f308285c2bfe4492859ff621335b7e` | Public community base |
| `7e0a54cfa017f5152ff308355de85a146f8e31f3` | Previous stack optimizer and baseline |
| `52a4e79034d598f1b29614a8d2c2d3b5d44812eb` | Alternative scalar allocator (snapshot tag `research/scalar`) |
| `e02328b5bf2aa5e5a166f52ccc000a1a0fc7772f` | Alternative allocator + bounded inlining (snapshot tag `research/scalar-inline`) |
| `5907ee36998af1ace820c24f22d00105f039b5f2` | Measured experimental MIR compiler implementation |
| `b46b0fac404b71920cff682231711f7cec819004` | Optimizer research checkpoint; subsequent profile script provisional |
| `78d10fdea8b6d9680508d85bcbf61f9e4be6f33c` | Checked ARM64 MIR target proof fixture |
| `452ae3a8b6d29de1932b4bf1875eafaf88f46528` | Provisional metadata (snapshot tag `research/arm64-proof`) |
| `0806b33fd7b9d83441c21e62fa1d7847e7f3bc66` | Contributed register allocation and instruction selection baseline |
| `120dd171388e49a71f21acacff25d9cb9a5f7006` | Contributed caller-saved allocation trial |
| `65fa7b08317380a29accf595290967c68bad3f17` | Selected alpha.2 compiler source |

The historical alpha.1 preview archive shipped the experimentally measured ARM64 compiler (SHA-256 `24958b23e68757367bdeb9f1c76d01f8e9e9117cc13e3f80c0ef1ec5ade682a2`) and the matching AnTT facade (SHA-256 `6cb1bdf3f3be88c7c9ae2adb16c582df4b65dbbc1b25bda87eb5c8999c32101e`). The latter is byte-identical to the facade in the public [community v0.1.0 arm64 release](https://github.com/xymoxy/rattle/releases/tag/v0.1.0-arm64-macos), whose archive hash is `ad161d5ba320c623bc8c5b9bf6d03b8c57b991165c5952224cfdb879398e4065`. Both are existing binaries; the compiler's exact source revision and qualification are described above. The publication check compiled the bundled hello program with strict O3/no fallback, confirmed zero reported misses, `hello` output, ARM64 Mach-O and valid ad-hoc signature. No heavy rebenchmark or proof campaign was performed. The original community documentation is retained with its assurance boundary clarified.

The alpha.2 archive contains the measured stage 3 compiler, 76,279,792 bytes (SHA-256 `c361dfae7b8ed3f07da03ca24c0827f51ad9c4e2b0d8f0223c70d85fe97ea2e7`), and the same AnTT facade as alpha.1. Stage 2 and stage 3 each built all 210 crates on native Apple M5 and produced byte-identical signed Mach-O executables. The source revision is `65fa7b08317380a29accf595290967c68bad3f17`; the alpha.2 release tag adds documentation and benchmark evidence. The emitted benchmark worker (838,608 bytes, SHA-256 `d1dae2744a66ff255801e3aa5dd97adf14eb38e7c29d77518b95e6f8b14c212a`) used explicit O3 with `--no-fallback`. The four contributed commits and subsequent selected optimization commits are preserved in history. [Measured evidence](../benchmarks/results/m5_final/metrics.json) covers empirical builds and validation, with machine-code refinement still open.

Original source authors and public Git history remain credited. Kian Konrad provided the optimization research and public release handoff. The experimental release is not an official Anthropic or Apple distribution.
