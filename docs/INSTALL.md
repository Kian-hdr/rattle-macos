# Install and build on Apple Silicon

This experimental CLI is an ARM64 Mach-O executable with its matching native AnTT facade dynamic library. The archive is ad-hoc signed, not Developer ID notarized. The executable's Mach-O minimum OS metadata is 15.0, but the preview was tested on Apple M5/macOS 27.2.1 only. macOS 26 and earlier Apple Silicon generations have not been qualified for this release. Review the research status before use. Use trusted source inputs and do not run unreviewed build scripts.

## Download and run

Prerequisites are Git, Python 3.10 or newer, and an Apple Silicon Mac (check `uname -m` shows `arm64`). From a terminal:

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

The archive installs `rattle` and `libantt_facade.dylib` side by side in `build/`. macOS may require a trust decision for a downloaded executable. Follow Apple's normal platform controls. A source build is also available. Do not remove system-wide security protections.

Compile the checked hello-world example:

```bash
RATTLE_PORT_ROOT="$PWD" RATTLE_BIN="$PWD/build/rattle" \
  ./research/arm64_optimizer/build-worker.sh \
  rattle/tests/programs/hello/src/main.rt build/hello --no-fallback
./build/hello
```

O3 with `--no-fallback` fails if the native optimization cannot be applied. `--whole-program` selects the other experimental scope. To inspect emitted image spans, add `--arm64-map build/hello.map.tsv`; the map contains the exact image digest. The wrapper `rattle/bootstrap/macos/rattle-macos build` also supports the community port's ordinary build path. The direct harness above specifically requests O3.

## Build from source

Use [community bootstrap instructions](../rattle/bootstrap/macos/README.md) for building AnTT and the native compiler. The full build needs the Rust version pinned in `antt/rust-toolchain.toml`, Python, and Xcode Command Line Tools. Bootstrap can be substantial; keep builds isolated and choose a conservative job count. Read the [previous optimization rebuild recipe](../research/arm64_optimizer/README.md) for stage-to-stage rebuild commands. The alpha.2 compiler was built in a fresh isolated native checkout. Full stage 2 and stage 3 builds each compiled 210 crates and produced byte-identical, ad-hoc-signed ARM64 binaries.

The [source provenance](PROVENANCE.md) distinguishes source branches and compiler byte hashes. Build from the pinned commit for a historical comparison, and retain the matching AnTT facade. Subsequent local builds may differ; record exact hashes. The archive contains the measured stage 3 compiler from source commit `65fa7b08317380a29accf595290967c68bad3f17`; the release tag adds documentation and benchmark evidence to that exact compiler source.
