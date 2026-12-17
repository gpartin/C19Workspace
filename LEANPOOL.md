# LeanPool handoff

The project registry tracks **upstream source ownership**. LeanPool curates
its own downstream copies. Review its [contribution guide](https://github.com/LeanPool/lean-pool/blob/a864a6194e66b814518e0100f6bb29105097700e/CONTRIBUTING.md)
and [current project tree](https://github.com/LeanPool/lean-pool/tree/main/LeanPool)
before proposing a change.

1. Look up the existing LeanPool theorem and compare statements, premises,
   provenance and imports. Reuse an existing project for an incremental
   proof. A Git repository split creates no entitlement to a new project card.
2. The pool already contains substrate action, variation and gauge dynamics
   in LatticeDiracDerivation. C19FieldSectors already contains the three
   sector results. Avoid submitting the same content again. A new upstream
   home need not move a downstream file. Preserve original attribution,
   license, AI provenance and exact commit links.
3. Prepare a small delta against a fixed upstream revision. Keep theorem names
   and assumptions stable. Exclude workspace paths, caches, manifests from
   unrelated projects, generated binaries and research scratch files.
4. Build the affected modules with the pool's exact options. Reproduce quality,
   style, lint, card and import-index checks in the full checkout before
   submission. Compare dependency and compile-cost changes. A targeted kernel
   check covers only its import closure.
5. Give the owner the diff, base revision, proof reports, proposed text and
   any outstanding checks. Submission is a separate owner decision.

For genuinely new work, the pool reviews mathematical significance, originality
and proof quality individually. Its contribution guide describes imports below
1,000 lines of original Lean as exceptional. No acceptance, score or separate
listing is assumed. Never duplicate a proof or alter its ownership solely
to change a ranking.
