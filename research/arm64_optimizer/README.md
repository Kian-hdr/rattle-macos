# ARM64 frame optimizer research

This worktree is based on the native community Mac Rattle port at revision `6256fe28c2f308285c2bfe4492859ff621335b7e`. The first candidate adds two local transformations in the native function emitter:

- Rebase large negative FP-relative frame loads and stores onto the fixed SP-relative positive offset when an unsigned scaled immediate encodes the exact address.
- Forward exact-width frame loads from locally tracked GPR values. Forget facts on control-flow boundaries, unknown instructions, aliased writes, overlapping stores and register clobbers. Narrow loads explicitly zero-extend. Reserve X15 as the existing offset scratch. Runtime routines remain on the original code path.

The model `model/src/Lib.antt` checks abstract address and frame-slot rewrite obligations, including disjoint writes, unaffected registers, and forwarded stored low bits. The separate mutation project intentionally changes the address claim and should fail. These are semantic lemmas under the explicit local side conditions; they are not a machine-verified ARM64 encoder or a proof of the implementation. MIR and contract proofs remain in the unchanged Rattle theorem/verdict pipeline. The pinned community port does not provide full ARM64/Darwin machine-model verification.

`fixtures/frame_stress.rt` exercises a large frame, mixed-width scalar storage, mutable references, calls, branches and loops. The baseline and candidate outputs are checked against optimized rustc on the identical source, then the repository's original proof and application fixtures are replayed.
