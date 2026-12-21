# Working with this repository

Rattle is a Rust-like language whose contracts and proofs are written in AnTT, a proof assistant. Neither is Rust, Lean or Agda, so read the matching skill before you write any.

| To write | Read |
|---|---|
| Rattle code, contracts or proofs (`.rt` files, `specs/`, `proofs/`) | [skills/rattle/SKILL.md](skills/rattle/SKILL.md), then the one below |
| AnTT definitions or proofs (`.antt` files) | [skills/antt/SKILL.md](skills/antt/SKILL.md) |

The compiler has to be [built from source](rattle/README.md#building-from-source) first, which takes hours. Check for `rattle/build/rattle` before you start that.

## Experimental Apple Silicon research release

Read [README](README.md), [installation](docs/INSTALL.md), [architecture](docs/ARCHITECTURE.md), [verification](docs/VERIFICATION.md), and [roadmap](docs/ROADMAP.md) first. This is an independent experimental continuation from the public community port. Reuse [`benchmarks/metrics.json`](benchmarks/metrics.json) and full results with their scope and actual test host. The optimized application path is unproved, and final ARM64 machine-code and Darwin correspondence remain open. The `research/arm64-proof` snapshot tag contains provisional metadata after its last checked target milestone. Keep changes isolated, capture exact source/check results, and use the documented upstream language skills for edits. See [starter prompts](docs/STARTER_PROMPTS.md) and [contribution guide](CONTRIBUTING.md). Expensive benchmark or self-host runs are opt-in commands for contributors.
