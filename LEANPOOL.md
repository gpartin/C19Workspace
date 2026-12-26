# LeanPool handoff

For every derivation repository, assemble its proposed LeanPool port in a
LeanPool checkout and run the shared gate before pushing:

```sh
python -X utf8 leanpool_precheck.py --pool <LeanPool checkout> --project <LeanPool module>
```

This checks generated indexes, builds the project's public imports, validates
the challenge/submission theorem pairs, and runs LeanPool's declaration linter,
style linter, and static repository quality check. A source build or a static
quality check alone cannot catch a missing challenge theorem. Re-run the gate
after every change to the submitted port or card. It operates on the downstream
LeanPool copy; C19Core and source derivations remain independent of LeanPool.

The `C19Core` and `LatticeDiracDerivation` prechecks also build both public
import trees and run [one combined Lean module](audit/LeanPoolCombinedImports.lean).
It loads the two public roots and their generated imports together, and checks
the reducible variational aliases, weighted scalar Laplacian equivariance,
and the vacuum Euler step used by Maxwell. This catches duplicate declarations
that separate project builds can miss.
On Windows the gate temporarily normalizes the two pair files to LF for LeanPool's
exact-text checker and restores their original bytes afterward.

The `--full-pool` option builds and audits the entire LeanPool checkout. It
requires a whole-pool build cache; a project-only cache has no build logs for
the other projects. The default gate covers the changed project's checks before
push, and LeanPool CI remains the final whole-pool check after push.

See the [19 December readiness review](READINESS_20261219.md) for the live card mapping and new proof coverage. The proposal and reconstruction below describe the previous edition. Metric and Gauge are currently attributed under LatticeDiracDerivation.

The proposed catalog maps each project to one proof owner. The five original project identifiers stay in use. Four extra entries require curator review. The proposal preserves old import paths and the combined sector theorem. Separate listings and scoring are LeanPool decisions.

| LeanPool module | Owner repository |
| --- | --- |
| C19Core | C19Core |
| C19Teleportation | LeanTeleportationDerivation |
| C19Gauge | LeanGaugeDerivation |
| C19OpticalMetric | LeanMetricDerivation |
| C19Maxwell | LeanMaxwellDerivation |
| LatticeDiracDerivation | LeanDiracDerivation |
| C19FieldSectors | LeanGravityDerivation |
| C19FreeWaveLorentz | LeanLorentzInvariance |
| C19Pulse | LeanDarkEnergyDerivation |
| KleinGordonDerivation | LeanKleinGordonDerivation |

The legacy C19FieldSectors package provides integration and compatibility for older clients. Its historic catalog identifier stays attached to the inverse-distance result. The package has no separate proposed card. C19Workspace coordinates builds and has no card.

## Protect accepted review changes

The actual proposed LeanPool Git branch must descend from a freshly fetched
official main. Run the read-only guard before generating a replacement port and
again before the standard precheck. It flags every changed/deleted existing
Lean proof or YAML card (generated Imports files excluded), not only changes
to theorem declarations. The baseline must be the exact accepted commit, not
an old owner tag or a stale fork.

    git -C <PoolReview> fetch upstream main
    python -X utf8 leanpool_review_guard.py --pool <PoolReview> --review-base upstream/main

Use origin/main instead if origin points at the official LeanPool repository.
When a file is deliberately changed, supply --review-file <review.json> with
the full base SHA and a changes mapping of each existing path to the specific
statement/proof-body comparison explaining why the change retains or extends
the reviewed work. This is a review acknowledgement, not a mathematical
equivalence proof; the compiled proof and existing registry gates still run.
The precheck integrates the same guard for real Git checkouts. Scratch exports
without Git metadata must be checked in the actual PR branch before submission.
## Review snapshot

`leanpool_review_snapshot_20261223.json` records all 456 accepted files across the
twelve C19 project cards at 8938132eae6adad5e81f3ab615f919b72a5214b6 (PR #1506).
The blob IDs include proof bodies, challenge/submission wrappers, imports and metadata.
The earlier `leanpool_review_snapshot.json` (431 files, eleven cards at
107e1d58ff1c5c5275a41816e2765f057641bc4d) is retained unchanged as historical evidence.
Select it explicitly with `--snapshot leanpool_review_snapshot.json` if needed.
After fetching official main, compare using:

    python -X utf8 leanpool_snapshot_diff.py --pool <PoolReview> --ref upstream/main

A difference is a review lead, not an equivalence decision. Backport proof
changes to the owning native repository, verify them and update the current
registry pins before opening the next PR. Keep historical evidence pins intact.

## Historical publication edition (not a current submission template)

The archived nine-project publication and its inventory remain pinned by
historical_pins.json. The current registry can advance while the original
publication evidence remains immutable. To reconstruct the historical edition
use the explicit historical dependency checkouts. For current PRs, begin with
fresh official LeanPool main and submit incremental owner-source changes;
never regenerate today's port from the archived edition.diff snapshots.

## Verify the owner sources

Use the pinned checkouts from the [workspace instructions](README.md). From the parent of Workspace, choose a new output directory and run

```sh
python Workspace/publication.py assemble Publication
cd Publication
lake build C19Publication
```

Each repository supplies native files, a reviewed publication patch, source and result hashes, attribution and licenses in its publication directory. Assembly uses Git to apply these patches in a temporary directory. It checks the 255 implementation modules and nine necessary forwarding imports. LeanPool is a module prefix in this build. No LeanPool repository or network access to LeanPool is required. Lake still needs the locked Mathlib dependencies. Build the native libraries separately to avoid loading two implementations under the same declaration names.

## Compare against the proposed local checkout

Use a checkout containing the proposed changes. The base commit in projects.json identifies the accepted snapshot before restructuring. From the same parent run

```sh
python Workspace/publication.py assemble Comparison --pool PoolReview
cd PoolReview
lake build LeanPool.C19Core.Imports LeanPool.C19Gauge.Imports LeanPool.C19OpticalMetric.Imports LeanPool.C19Maxwell.Imports LeanPool.LatticeDiracDerivation.Imports LeanPool.C19FieldSectors.Imports LeanPool.C19FreeWaveLorentz.Imports LeanPool.C19Pulse.Imports LeanPool.KleinGordonDerivation.Imports
cd ..
python Workspace/publication_check.py Publication PoolReview declarations.csv
```

Use fresh builds of the exact checked sources. The checker compares the assembled source bytes with normalized line endings, then exports declarations from each build in a separate Lean process. It checks both directions for missing modules and declarations, compares types, universe parameters, safety and axiom dependencies and rejects unapproved axioms. The proof bodies are covered by the source comparison.

One generated theorem, KleinGordonFormal.potentialTangent.eq_1, can spell the nested Dual abbreviation differently. The [Lean checker](audit/Dual.lean.in) expands this one abbreviation. Lean.Kernel.isDefEq checks the entire type before the comparison can use that expansion. The report retains both original type hashes. All other declarations require a direct signature match. The [migration audit](audit/README.md) checks historical native names separately.

The equality claim covers the publication implementation. Catalog metadata, challenge wrappers, compatibility submissions and historic research remain in their respective repositories. The native APIs preserve older interfaces. The reviewed optical limit has the native alias speedLimitEventually. Keep the licenses, historical author credits, AI disclosures and exact source links when changing pins.

Before requesting review, check the [contribution guide](https://github.com/LeanPool/lean-pool/blob/3bd5a9a3fa55fc75099ac90a48da4cafe8e08151/CONTRIBUTING.md), run the registry, formalization, import index, quality, lint and challenge checks and compare the accepted theorem inventory. Give the owner the local diff and review reports. Submission requires separate approval.
