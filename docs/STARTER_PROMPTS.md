# Starter prompts

Copy a prompt into a coding assistant working with the public source. Review the results and use trusted inputs.

**Get started**

> Read README.md, docs/INSTALL.md and AGENTS.md. Identify my Apple Silicon and macOS version, explain the experimental status, and help me compile the hello example against the preview's exact source and archive. Report the command, output and any missing prerequisites.

**Understand the compiler**

> Read docs/ARCHITECTURE.md, the source-backed MIR and ARM64 implementation links, and docs/VERIFICATION.md. Explain the compiler pipeline and trace the register and frame access example, distinguishing the current optimizer from the separate register-allocation branch.

**Reproduce performance**

> Read benchmarks/README.md and benchmarks/metrics.json. Describe the exact comparison, fixture and source hashes, and CPU/elapsed/RSS methodology. Prepare the isolated run with pinned revisions and explicit output directory. Ask before starting a long benchmark. Do not claim new measurements until the outputs match.

**Continue proof research**

> Read docs/VERIFICATION.md and docs/ROADMAP.md. Check the relevant research snapshot or branch and negative-control tests. Identify one bounded open issue and propose a testable change with the correct target and proof assumptions. Preserve existing verification claims and separate the empirical and theorem-backed evidence.
