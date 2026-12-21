# Contributing to Rattle for macOS

Start with [installation](docs/INSTALL.md), [architecture](docs/ARCHITECTURE.md), the upstream [Rattle and AnTT skills](skills), and [verification status](docs/VERIFICATION.md). Pick a scoped issue from the [roadmap](docs/ROADMAP.md) or GitHub issues. Use a dedicated branch and an isolated build directory. Describe the source commit, hardware/OS, commands, actual outcomes and any limitations.

- Use Apache-2.0-compatible contributions and preserve upstream copyright, authorship and file notices. By submitting a contribution you license it under the project's Apache-2.0 terms, as described in section 5. Call out any third-party material and its license.
- Make focused changes with reproducible examples, relevant tests and explicit assumptions. Record negative proof controls where applicable.
- For performance changes, compare the strongest available baseline, same source and oracle, CPU and wall time, RSS, size and build cost. Avoid mixing held-out workloads or timing concurrent builds. Report failed and fallback cases as well as gains.
- For proof work, exact target, theorem/cache dependencies and emitted byte binding matter. Native execution alone is not a proof. Do not claim production readiness or native proof coverage beyond checked artifacts.
- Keep local credentials, machine paths, caches and nonpublic data out of commits and issue attachments. Run tests only on trusted inputs.

Brief pull requests should include the motivation, changes, verification commands and the intended acceptance check. New contributors can start with docs or reproduction without needing a private repository or a full proof campaign. Stable-release requirements remain on the roadmap.
