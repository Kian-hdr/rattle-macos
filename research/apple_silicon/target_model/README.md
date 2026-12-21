# ARM64/Darwin MIR target model

This experiment adds an explicit `arm64_macos` target record to `RattleLanguage.Target` and checks the existing generic `IsValidTarget` obligations. It records 64-bit little-endian pointers and 16 KiB native virtual-memory pages. It asserts the existing Rattle integer-layout choices; their correspondence with Darwin and the native emitter still needs qualification. The model deliberately does not activate the existing x86/Linux verdict path for ARM64.

The proof establishes a target record and target distinction. The complete target-specific program theorem, Darwin runtime/interface semantics, machine instruction refinement and executable proof remain separate required stages. A target record is not machine-code verification.

```bash
cd research/apple_silicon/target_model
antt check --no-cache src
```

From the repository root, generate the existing logic mounts (including the upstream call-table dependency of the proof test), then replay the target model and the upstream pure MIR theorem at the actual `arm64_macos` target:

```bash
python3 rattle/bootstrap/macos/generate_mounts.py
python3 research/apple_silicon/target_model/qualify.py --antt /path/to/antt --output build/target_qualification
```

The pure fixture reuses the upstream `Seven.antt` program and proof in a new generated test copy, with the target changed to `arm64_macos`. It uses the test's bare loader and empty system-call table because the program has no host effects. The wrong target page-size assertion and a changed expected return value must fail. The generated tests retain the upstream copyright and license.
