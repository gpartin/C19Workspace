# Review of the C19 migration

This review covers all seven repositories whose production sources or toolchains changed, including results moved into Core, Maxwell and Gravity. The other seven baseline repositories retain their original Git objects and dependency locks. Those unchanged trees were checked by revision identity. The frozen Dark Energy release and archived submission projects were excluded from the rebuild. Historical challenge assumptions have no role in this comparison.

## Compiled comparison

All **2,978** named declarations matched, with identical foundation sets. The current pins have 2,938 direct matches, 22 matches after checking Mathlib instance changes and 18 matches after accounting for five private definitions becoming public and the declarations that use them. The original migration had 2,956 direct matches. The visibility comparison recognizes only the exact names in EXPOSED in compare.py. It retains both original and current hashes in checked.csv. All 239 original production modules and 281 current modules were inspected. There were 7,769 original and 7,763 current compiled entries including compiler-generated helpers. Lean can regenerate auxiliaries, so the entry count is separate from the named proof inventory.

| Before | Original production modules | Named declarations |
| --- | ---: | ---: |
| Lean 4.33.1, RedShift and Schrodinger | 30 | 206 |
| Lean 4.35.0-rc2, Dirac, Gauge, Metric, Lorentz and C19FieldSectors | 209 | 2,772 |
| **Total** | **239** | **2,978** |

The [mapping](migration.csv) includes 1,784 named theorems, private declarations and definitions. Its locations refer to [original commits](../inventory/projects.json) and [successor pins](../projects.json). The current export covers 281 modules, including the shared foundations. This count includes forwarding modules and new modules.

[Export.lean.in](Export.lean.in) traverses the compiled module tables. It serializes elaborated expressions using de Bruijn indices, including implicit arguments, binder kinds, constants, universes, literals, projections and let bindings. It records the declaration kind, unsafe flag and the full set returned by `collectAxioms`. [compare.py](compare.py) checks coverage and rejects custom axioms and dependencies beyond `propext`, `Classical.choice` and `Quot.sound` throughout the exported modules. Generated helper declarations enter that dependency audit. Signature pairing covers the named declarations in the mapping.

Names of bound term variables, expression metadata and module prefixes of relocated private names are ignored. Public names, binder kinds, explicit and implicit premises, and the exact foundation sets must match. [Instances.lean.in](Instances.lean.in) handles two changes in how Mathlib supplies instances. Each closed candidate must pass the Lean kernel's definitional equality check against its local representative before comparison. A separate example checks the real extended norm against the absolute value, and another checks uniqueness of the complex polynormable instance. This is a comparison across two environments. It provides no blanket guarantee about arbitrary Mathlib definitions, definitional unfolding of every proof body, notation, tactic behavior, runtime behavior or physical interpretation.

A separate scan exposed changes to generated names, including simplification and pattern matching helpers, proof auxiliaries, a macro implementation and generated universe labels. The two `Probe.noConfusion` names and the four `eq_def` names tested in [Generated.lean](Generated.lean) all resolve on demand in the current environment. Code that addresses compiler-internal names directly is outside the compatibility guarantee.

## Legacy imports

All 37 previously missing names were checked in five independent single-import clients, for 185 successful checks. The old imports were `LeanEinstein.Corkscrew`, `LeanEinstein.ApprovedLight`, `LeanEinstein.Stage2.CorkscrewMaxwell`, `LeanLorentz.VacuumSectorChecks` and `LeanLorentz`. A separate source dependency scan found no remaining missing routes among the 21 originally flagged paths. Each affected upstream repository tests an isolated representative in CI. Lorentz explicitly pins Gravity so the independent Maxwell repository keeps its smaller dependency set.

## Disposition of all 46 repeated groups

The [source ledger](repeated.csv) gives a location for every occurrence. The groups come from normalized fragments of at least 60 characters in more than one source repository. Matching fragments alone cannot justify deleting a theorem.

| Groups | Reason | Decision |
| --- | --- | --- |
| 1–17 | Dark Energy V1 and Core share field, geometry, action and helper definitions | Preserve V1 as an independent pinned reference. Use Core for new work. The separate finite-action and periodic-geometry comparison is available through `c19.py compare`. |
| 18–21 | Dirac reference potential and first variation appear in a different state and bond representation | Retain the compatibility representation. Check agreement for arbitrary inputs through typed conversions. These checks apply to the reference potential only. |
| 22–32 | Klein-Gordon and Schrodinger snapshots overlap their challenge submissions | Keep the submissions reproducible with their original dependency boundaries. Direct new consumers to the owning derivation. |
| 33–46 | Gravity and the Core stencil use distinct historical names for the same Fourier and moment results | Use Core as the default import for new consumers. Preserve historical Gravity names and enforce agreement with Lean. |

[Repeated.lean](Repeated.lean) checks the 18 active pairs. For functions this checks equality by reduction. For proof terms it checks that the propositions agree, using proof irrelevance. The number of repeated source groups remains 46. Rewriting the historical submissions or silently deleting the old namespaces would weaken reproducibility.

## Reproduction

1. Check out the revisions linked above. Use the corresponding Lean toolchains and Mathlib pins in separate build directories. Compile the modules in each `.modules` list with their own dependencies. Use the native package builds or compile the exact source files in import order with `lean -o`. Do not mix old and current build roots.
2. The older Lorentz and C19FieldSectors manifests pin Dirac at `b9a928a71`. The shared baseline uses `b8e8807cb`. The Lean source differences between these revisions are outside the transitive import closure of those two clients. The named checks use the common modules only.
3. For each lane set `LEAN_PATH` to the corresponding built library roots including Mathlib. From this workspace run `python audit/compare.py old33 OUT`, `python audit/compare.py old35 OUT` and `python audit/compare.py current OUT` with the matching Lean executable selected by `--lean`. Use a private directory outside the checkout for OUT. A deprecation warning for the legacy real-norm theorem spelling is expected under Lean 4.36.
4. Run `python audit/compare.py compare OUT` to generate the row-level hashes, foundation sets and classifications in `OUT/checked.csv`. Generate these exports locally from the specified sources. A supplied JSON file alone does not authenticate compilation.
5. With the current library roots selected, run `lean audit/Repeated.lean` and `lean audit/Generated.lean`, followed by `python audit/clients.py`. Registry CI runs `python audit/test_compare.py` for coverage and failure controls. These Python tests supplement the Lean checks.
