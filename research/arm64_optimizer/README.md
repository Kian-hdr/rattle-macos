# ARM64 frame optimizer research

This worktree is based on the native community Mac Rattle port at revision `6256fe28c2f308285c2bfe4492859ff621335b7e`. The first candidate adds two local transformations in the native function emitter:

- Rebase large negative FP-relative frame loads and stores onto the fixed SP-relative positive offset when an unsigned scaled immediate encodes the exact address.
- Forward exact-width frame loads from locally tracked GPR values. Forget facts on control-flow boundaries, unknown instructions, aliased writes, overlapping stores and register clobbers. Narrow loads explicitly zero-extend. Reserve X15 as the existing offset scratch. Runtime routines remain on the original code path.

The model `model/src/Lib.antt` checks abstract address and frame-slot rewrite obligations, including disjoint writes, unaffected registers, and forwarded stored low bits. The separate mutation project intentionally changes the address claim and should fail. These are semantic lemmas under the explicit local side conditions; they are not a machine-verified ARM64 encoder or a proof of the implementation. MIR and contract proofs remain in the unchanged Rattle theorem/verdict pipeline. The pinned community port does not provide full ARM64/Darwin machine-model verification.

`fixtures/frame_stress.rt` exercises a large frame, mixed-width scalar storage, mutable references, calls, branches and loops. The baseline and candidate outputs are checked against optimized rustc on the identical source, then the repository's original proof and application fixtures are replayed.

## Rebuild from the pinned baseline port

Use Python 3.10 or newer and the pinned community Mac compiler with its original native AnTT dylib. Keep `BASE_PORT` and `UPSTREAM` as the absolute source paths to the qualified community port and official AnTT checkout. The official standalone AnTT must be built first.

```sh
python3 rattle/bootstrap/macos/generate_mounts.py
python3 rattle/bootstrap/macos/generate_sources.py "$UPSTREAM/antt/target/release/antt"
python3 rattle/bootstrap/macos/build_rattle.py build-rattle \
  "$BASE_PORT/build/rattle" build/opt_stage1 \
  --dylib "$BASE_PORT/build/libantt_facade.dylib" -j 6
python3 rattle/bootstrap/macos/build_rattle.py build-rattle \
  build/opt_stage1/rattle build/opt_stage2 \
  --dylib build/opt_stage1/libantt_facade.dylib -j 6
python3 rattle/bootstrap/macos/build_rattle.py build-rattle \
  build/opt_stage2/rattle build/opt_stage3 \
  --dylib build/opt_stage2/libantt_facade.dylib -j 6
cmp build/opt_stage2/rattle build/opt_stage3/rattle
```

Copy the qualified `opt_stage3/rattle` and `opt_stage3/libantt_facade.dylib` into this worktree's `build/` directory before running the research tools. Do not substitute these files for the pinned baseline. To test the abstract model, use the official `antt check --no-cache` on `research/arm64_optimizer/model/src`; the `model_mutation/src` counterpart deliberately fails. The project assumes this repository's own `antt/lib` source, which retains the pinned library contents.

The differential fixture command is `python3 research/arm64_optimizer/check_fixture.py --baseline-port "$BASE_PORT" --candidate-port "$PWD" --output "$PWD/build/fixture-run"` with Rust 1.99.1 available on PATH. `check_assurance.py`, `time_verified.py`, and `benchmark.py` each accept explicit project/source/fixture paths; consult their `--help` and use fresh output directories. Run measurements after all compiler builds and unrelated benchmark processes finish. The source inputs, test fixtures and formal claims are common to both compiler variants.
