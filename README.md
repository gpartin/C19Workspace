# C19 proof workspace

Use this repository to locate results, check revisions and build related Lean
projects against one Mathlib installation. Each mathematical project has its own
Git history, test entry point and review. A project can build from its own
Lake manifest without the workspace or LeanPool.

[Migration audit](audit/README.md) | [Current pins](projects.json) | [Original source search](ProofIndex.html) |
[Current declaration locations](inventory/locations.csv) | [LeanPool handoff](LEANPOOL.md)

[Paper version registry](paper_registry.json) | [Paper maintenance procedure](PAPER_MAINTENANCE.md)

[Support independent mathematical research](https://emergentphysicslab.com/sponsor)

The [publication verifier](LEANPOOL.md) reconstructs the reviewed Lean sources from nine independent owner repositories. It can also compare them against a local catalog checkout, declaration by declaration.

## Before starting a proof

Use the [live proof explorer and discovery guide](research/README.md) and [research question inventory](RESEARCH_QUESTIONS.md).
`c19.py before` scans current working trees including uncommitted Lean work.
Run it before writing a new proof or reopening a stage. Use `NEW` for a
proposed derivation. Source search is independent of the LeanPool publication export.

```sh
python -X utf8 c19.py scan --mode public --refresh
python -X utf8 c19.py scan
python -X utf8 c19.py before LeanDarkMatterDerivation DM-ANGLE
python -X utf8 c19.py search weakPersistence
python -X utf8 c19.py impact DarkMatterReview.combinedSurplus
```

## Start with a clean workspace

Use Git, elan and Python 3.10 or later. Create an empty parent directory for
the release checkout, separate from the directory that holds your research
branches. To reproduce a specific release, select its C19Workspace commit
before cloning the pinned projects. From the empty release directory run

```sh
git clone https://github.com/gpartin/C19Workspace.git Workspace
python Workspace/c19.py validate
python Workspace/c19.py clone --dry-run
python Workspace/c19.py clone
python Workspace/c19.py status
cd Core/C19Core
lake exe cache get
lake build
cd ../..
python Workspace/c19.py doctor
python Workspace/c19.py link
python Workspace/c19.py verify C19Core
python Workspace/c19.py compare
```

The clone command checks out pinned commits with detached HEADs. It leaves
existing directories alone and reports drift. Create a topic branch before
editing. The exact Lean toolchain and Mathlib revision for the active shared
lane are recorded in `projects.json`. Use a clean commit for each dependency.
The CLI checks out no LeanPool repository. For downstream LeanPool work, configure
one existing shared checkout with `c19.py leanpool configure --pool PATH`,
then use `c19.py leanpool status`, `run` and `precheck` (see [handoff](LEANPOOL.md)).
The shared exclusive lease rejects alternate checkouts and avoids duplicate clones.

Registry CI runs the actual clone and status commands in a disposable release
directory. It checks that every registered project revision and older pinned
dependency can be checked out from public Git. The Lean builds and proof
audits in the following steps verify the resulting sources.

### Verify a C19Core update

The [downstream build workflow](.github/workflows/core-consumers.yml) runs on
workspace pull requests and is also called by C19Core pull requests. The
required result checks the whole matrix when workspace pins or matrix code
change and records that the matrix is unnecessary on unrelated workspace PRs.
The matrix audits the proposed C19Core
commit and builds every shared-lane package whose pinned Lake manifest uses
C19Core, including the Bridge and Packets companion packages. Each build
checks the resolved Core commit afterward. The workflow substitutes the new
Core commit in a disposable lock and reports dependency changes that require
a coordinated update. Owner manifests and historical snapshots keep their
published revisions.

Run the same workflow manually before preparing a pin update by supplying
the full public C19Core commit as `core_sha`. Promote the proposed pins after
both the downstream builds and registry checks pass.

Changes to workspace `main` go through a pull request. GitHub requires the
`registry`, `clean-checkout`, and `Core compatibility result` checks against
the latest base. A manual candidate run is useful for investigation. The pull
request runs the checks used for merging.

By default the shared package directory is Core/C19Core/.lake/packages.
For an existing cache set C19_PACKAGES_ROOT or put its absolute path in
Workspace/local/cache.txt. The directory contains mathlib, batteries and the
other pinned packages. `link` writes local .lake/package-overrides.json files
only for the shared lane. It rejects conflicting overrides and mismatched
commits. It never overwrites the portable manifests. When upgrading, review
and retire obsolete local override files before re-linking. Ordinary Lake
builds can read changed sibling worktrees. Run doctor again before release.

### Local research without a duplicate Mathlib installation

`python Workspace/c19.py research-preflight <owner-repository> --checkout <checkout>` checks an existing research checkout against the shared registry, exact dependency configurations, installed compiler, compiled Mathlib and local package revisions. Add `--build` only to run a normal `lake build` with explicit shared package overrides; it does not replace the project-specific owner audit. The check permits edits to research Lean files, not local dependency drift. Missing or mismatched dependencies, another physical Mathlib directory, and conflicting overrides fail closed. Use hosted CI or coordinate the shared lock/cache update rather than running bare Lake. This local entrypoint never installs toolchains or fetches dependencies. The maintainer's single central bootstrap remains separate.

### Experimental software (source-only discovery)

`C19DeterministicRuntime` is an active Rust/Lean computational experiment, not a
completed derivation publication, LeanPool submission, or a shared-lane build.
The `experimental` lane registers a source snapshot and its exact, separate
Lean/toolchain, Mathlib and Core pins. The workspace can clone and index that
source as data; it neither compiles it in the 4.37.0 shared matrix/cache nor
runs its code through research discovery or local compiled inspection. Do not
install a second local package cache to satisfy discovery. Use the owner's
pinned hosted checks while its research is active. Compatibility with the
current shared lock needs a separate, reviewed migration before promotion.

The reviewed initial runtime revision is
[`c1af7e4`](https://github.com/gpartin/C19DeterministicRuntime/tree/c1af7e4dfadebe1e5d1c2d2f1baf564bd8e9f7b2)
(Lean 4.36.0, Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`, Core
`49a92eebe11889fa9c152906d7bf5aa3e10b93ff`), with successful
[Lean proofs](https://github.com/gpartin/C19DeterministicRuntime/actions/runs/53019577842)
and [Rust checks](https://github.com/gpartin/C19DeterministicRuntime/actions/runs/53019577862)
at that exact revision. These checks establish scoped formal statements and
prototype tests, not arbitrary Rust/Lean equivalence, native gate composition,
intelligence, or physical validity.

### Reproduce the updated derivations

The top-level commits in `projects.json` select the owner checkouts. Some
downstream manifests still import an earlier commit. For those exact
`dependency_pins`, `clone` makes a separate detached local clone under
`Workspace/local/dependencies/<project>/<commit>`. Run the full clone
before linking. The checked-out parent supplies the local package in each
Bridge or Packets manifest. Both `doctor` and `link` check the separate
pins. Any other revision or dirty dependency fails verification.

The Lean 4.37.0 migration uses the same active toolchain and Mathlib lock across
all shared projects. The separately reviewed Maxwell and Schrödinger root
revisions remain source-only dependency pins for consumers that depend on
those exact roots; their later companion-package metadata leaves the root
sources unchanged. Existing historical dependency pins remain available for
review and publication reconstruction. The four external submission lanes and
the empty placeholder retain their original pins.

The registered Langlands snapshot is a compatible port of the previously
reviewed stable research snapshot, not a migration or replacement of the
newer active owner research branch. The public discovery view follows the
repository's current default branch; the pinned view follows this registry.
The immutable research register, original inventory and archived paper
source links continue to identify their original reviewed versions.

Run these commands from the workspace parent after the setup above.

```sh
python Workspace/c19.py verify LeanDiracDerivation
python Workspace/c19.py verify LeanMaxwellDerivation
python Workspace/c19.py verify LeanKleinGordonDerivation
python Workspace/c19.py verify LeanRedShiftDerivation
python Workspace/c19.py verify LeanSchrodingerDerivation
python Workspace/c19.py verify LeanMetricDerivation
python Workspace/c19.py verify LeanLorentzInvariance
```

These checks include both bridge packages, both packet packages and the
aperture and material pickup audits. Dark Energy uses the active shared Lean
and Mathlib lock; its original V1 environment is archived in the owner repository. Verify V1 and the action bridge using
the same shared cache, not another dependency installation:

```sh
python Workspace/c19.py link LeanDarkEnergyDerivation
python Workspace/c19.py verify LeanDarkEnergyDerivation
```

The verifier checks each dependency against the owner's manifest before
running. Historical releases and external submission snapshots retain
their original immutable pins.

## Where proofs live

| Directory under the workspace parent | Responsibility |
| --- | --- |
| Core/C19Core | V3.7 fields, action, independent stationarity, first variation, unrestricted force, centered step and optional stencil/incident imports |
| Derivations/LeanDiracDerivation | Dirac chain, historical reference action and FieldBridge |
| Derivations/LeanMaxwellDerivation | Axial wave, readout and its Maxwell limit |
| Derivations/LeanNewtonDerivation | GR-MOTION, material release and the Newtonian test-body limit. Imports LeanGravityDerivation and C19Core |
| Derivations/LeanGravityDerivation | Weak clock response, Green function and inverse-distance limit. Two-body motion remains outside the result |
| Derivations/LeanMuonDerivation | Homogeneous rest-spectrum constraints from the native action |
| Integration/C19FieldSectors | Legacy import paths, simultaneous statement of separate sector results and distinct-launch obstruction |
| Derivations/LeanGaugeDerivation | Gauge geometry, phase current, charge and obstructions |
| Derivations/LeanMetricDerivation | Optical metric and boundary checks |
| Derivations/LeanLorentzInvariance | Seven stages, importing the action and the two free-wave descriptions directly |
| Derivations/LeanKleinGordonDerivation, LeanSchrodingerDerivation, LeanRedShiftDerivation | Independent theorem chains on the shared compiler. Their assumptions stay local |
| Derivations/LeanDarkEnergyDerivation | Preserved V1 snapshot, action bridge and delayed receiver. The comparison command checks its finite action and periodic geometry on the shared compiler. The active port uses the shared toolchain; the historical V1 environment remains archived |
| Derivations/LeanDarkMatterDerivation | Local and regional clock inference, transient surplus and separate V3 optical trials |
| Derivations/LeanLensingDerivation | Light deflection and propagation on stated preparations. V3 Dark Matter has a separate research revision requirement |
| Derivations/LeanLanglandDerivation | Exact selected C19 stencil arithmetic, genus-one companion curve and nearest-neighbor same-Jacobian control; modular identification is external and a native Hecke mechanism remains open |
| Derivations/leanrhdetivation | Public GitHub spelling for LeanRHDerivation. C19 directional sampling and divisibility bounds |
| Derivations/LeanHiggsSelfCouplingDerivation | Reserved upstream repository with no proof target |
| Submissions/Palomar and Submissions/Lax | Four independent distributions with their own pins and checks |

## Find, verify and extend

- `python Workspace/c19.py archive substrate_action` finds historical migration locations.
  Download ProofIndex.html and open it locally for a wider search of the
  14 original repository snapshots. These are lexical matches. See the source
  theorem for section variables and assumptions.
- `status` checks all registered checkouts. `doctor` also checks dependencies.
  `verify LeanMetricDerivation` runs its project-specific proof checks.
  `build LeanMetricDerivation` uses the normal default target.
- `compare` loads the exact Dark Energy V1 substrate file by Git revision into
  a temporary proof with [the action comparison](comparison.lean.in) adapted
  from [C19FieldSectors](https://github.com/gpartin/C19FieldSectors/blob/04d1a57326b30c368095cc8e95f18757ae48890e/LeanEinstein/Stage2/FreeDiracSector.lean).
  The equality is before linearization. This does not recheck the cosmological
  inference or reproduce the full V1 release.
- `disk` and `cleanup --dry-run` report local build sizes without deleting
  anything. `upgrade` reports version boundaries. `new LeanExample --dry-run`
  previews a fresh sibling library with the current Core pin. Omit --dry-run
  to initialize it locally. The generated neutral README and standard
  `.github/FUNDING.yml` include the optional lab sponsorship links. Run Lake in
  that directory to obtain a manifest.
  Review and register the new project after verification.
- `python Workspace/test_c19.py` exercises local safeguards. `leanpool`
  prints the review procedure; its guarded `configure`, `status`, `run` and
  `precheck` subcommands select and reuse the existing review checkout. No
  built-in command pushes, publishes, or posts.

## Migration record

The pre-migration index covers 115 refs and 458 main-tree Lean files.
[Source ownership](inventory/ownership.csv) records the original 205 selections.
[Locations](inventory/locations.csv) records all 205 destinations, including
162 in Core. The 19 phase-current declarations stay with Gauge, 14 carrier
definitions with Dark Energy, four component/force results with Metric, five
action adapters with Lorentz and one action comparison with Dirac. Keep
sector hypotheses at their source until an independent generalization is
proved. The compiled stationarity and component-force formulations have
separate proof roots. See [the framework](https://github.com/gpartin/C19Core/blob/42fa2f292425e150ec916830c7422ad3d5ef5d6b/FRAMEWORK.md)
for the exact equations, conventions and authority hashes.

The integration audit checked 36 named results. All 26 historical
LeanEinstein submodules also built individually. Each consumer's verifier
runs in its own repository. A successful integration build alone does not
check unrelated downstream proofs. The source index and its SHA-256 file
preserve links to earlier evidence. Neither declaration counts nor matching
names constitute proof equivalence.

## Review order and rollback

Review Core first, then Maxwell, Gravity and Dirac. Review Gauge before Metric,
and Dirac before the integration and Lorentz changes. The three standalone
equation projects can be reviewed independently. See [migration PRs](REVIEWS.md).
The workspace pins reviewed branch commits even while a PR is open. Re-pin
after a squash or rebase. Do not delete a branch holding a pinned commit.
Keep a copy of projects.json for each verified cohort. To replay an older
cohort, check it out in a separate parent directory and clone from its pins.
The original main revisions remain in [inventory/projects.json](inventory/projects.json).
Never apply a bulk Lake update across the historical submissions.
