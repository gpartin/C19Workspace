# Proof discovery across C19 projects

C19Workspace owns discovery. Each proof stays in its own repository. The LeanPool publication mapping and the historical migration inventory are separate. No consumer needs to import C19Workspace or LeanPool.

## Start here

Run these commands from C19Workspace with Python 3.10 or later and Git.

```sh
python -X utf8 c19.py scan --mode public --refresh
python -X utf8 c19.py scan --mode pinned
python -X utf8 c19.py scan
python -X utf8 c19.py before LeanDarkMatterDerivation DM-ANGLE
python -X utf8 c19.py before NEW "inward acceleration from a residual chi depression"
python -X utf8 c19.py search "1/r" --limit 5
python -X utf8 c19.py impact DarkMatterReview.regionalSurplus
python -X utf8 c19.py issues
```

Open `local/research/local.html` in a current browser. The dashboard is a single offline HTML file. No web server, JavaScript package installation or external services are needed. The project map follows imports in both directions. Select a result for its Lean declaration, section context, source link, compiled type if available, axiom list, references and related questions. Reuse opportunities are ordered by the number of open questions shortlisting a result. This measures possible reach, not scientific importance.

| View | Inputs | Output |
| --- | --- | --- |
| local | Sibling working trees including untracked, non-ignored Lean files and any explicitly configured local siblings | `local.html` |
| public | Default branch commits from isolated bare Git mirrors of the registered public projects | `public.html` |
| pinned | Exact Git trees specified by [projects.json](../projects.json), read without switching branches | `pinned.html` |

The public view needs no sibling clones. Run `--refresh` when online. Reading the public snapshots later uses the existing mirrors. For the other views, use the workspace checkout instructions first. Scans never switch branches, build untrusted provider code or change pins. The command fails on missing required inputs. Local edits in a research checkout can legitimately cause the separate release `doctor` to report drift.

`scan` regenerates the dashboard, compressed JSON and change report in `local/research/`. The first scan establishes a baseline. Later scans compare named signatures, contexts and proof bodies. Comments and formatting are not a dependable semantic change test. An absent declaration can represent a move or rename. Save a change report before the next scan if it is needed as evidence. `search`, `issues`, `dashboard` and `impact` use a saved snapshot when present. Use `scan` to refresh. The old source search is `c19.py archive`.

The reviewed historical-results register in `research/catalog.json` links exact older proofs and their
original verification runs separately from current source matches. `search` and `before` display those
records first when the canonical name, spelling variant, or historical ID matches (for example,
`Zitterbewegung`, `zitterbug`, or `DIRAC-022`). These records do not mark current acceptance or close
a current question. Read the recorded scope and revalidate or port the prior result before proposing
a duplicate derivation. The generated `RESEARCH_QUESTIONS.md` includes the same separate register.

## Required pre-proof check

1. Start with `before PROJECT "precise mathematical goal"` or a problem ID. It always rescans local sources. It also includes the latest cached public results when available. Review the coverage, commits and any differences. A problem ID selects the recorded gap. A free-text query still needs a human statement of that gap.
2. Read `local/research/preflight/PROJECT.md`. Inspect the nearest results, counterexamples, action versions and required pins. A compact launch, a populated background and a vacuum preparation are separate hypotheses. A single witness must satisfy all requirements when the intended conclusion is simultaneous.
3. Record the decision to import, generalize or prove only the missing step. Test the actual provider in the consumer using `#check` and compile a proof application. Compare the full type, implicit parameters, definitions and limits. An exact-looking signature is insufficient.
4. Run the owner verification and axiom audit. Check reverse dependencies before moving pins. Refresh discovery after a change. This is an agent instruction, not a wrapper around Lean or a restriction on downstream builds.

Example: `DarkMatterReview.combinedSurplus` concerns three separate first-contact trials. `LightDeflection.Dynamic.Flyby.Modes.weakPersistence` assumes a different preparation and a speed condition. The latter is a possible source of lemmas. It cannot be applied to the former solely because both concern inward response. The V3 verifier's additional lensing pin is read independently from the Lake dependencies. A mismatch remains visible even if both checkouts compile individually. The standard Dark Matter workspace verification is for the base library. Run `python -X utf8 V3/verify.py` in its owner checkout with the stated lensing revision for the separate V3 audit.

## Lean evidence and search boundaries

Source discovery includes named theorems, lemmas, definitions, structures, inductives, axioms and related declarations in Lean files, including audit files. It masks strings and nested comments and records source signatures and visible section variables. It is a lexical inventory. Macros, generated declarations, local notation, scoped commands, elaborator-generated instances and unusual syntax can require Lean inspection. Axiom and placeholder indicators are warnings. A source-only entry has no inferred verification status.

After a trusted local build, optionally run

```sh
python -X utf8 c19.py inspect C19Core LeanGravityDerivation LeanLensingDerivation LeanDarkMatterDerivation
python -X utf8 c19.py scan
```

The Lean driver imports the existing local objects and reads the full types, collected axioms and direct constants in the theorem types and proof terms. It runs only when explicitly requested on trusted local builds. It uses the local toolchain and dependency paths. The Dark Matter reader also recognizes its separate V3 output directory. The source digest must match at the start and end and on reuse. An object match means a declaration with the same module and name was loaded. This cannot establish that the local build was fresh before inspection or that its dependencies were audited. Rebuild and audit the consumer for that. Public and pinned views deliberately exclude machine-local evidence.

The search combines exact symbol matches, tokenized names, mathematical terms, declared aliases and scope notes. Type and proof references use unique resolved names where compiled evidence exists. Other references are lexical suggestions restricted to the same module or unambiguous direct imports. Shared names may be omitted. The project map distinguishes source imports, Lake pins and extra verifier pins. Similar signatures normalize whitespace and remove declaration names. Compare namespaces, hypotheses and bodies before consolidating. Generated guides describe the outer form and identifier only. Curated notes and source comments have separate labels. Never treat them as a verified translation.

## How to interpret results

For each question the scorer searches the stated goal, its missing implication and mathematical terms. It separates binder text from the conclusion, normalizes notation, weights uncommon terms, and looks for patterns such as finite sums, bounds and spectral identities. These are source-text heuristics. Inspect the displayed hypotheses before reusing a result. The search does not unify Lean terms or establish that assumptions hold.

The owner result section shows an [application](applications.json) only when its owner declaration is present in the scanned view. Inspect the object status and the stated scope. The packet libraries and action comparisons live in downstream Lake packages inside each owner, under `Packets/` or `Bridge/`. Their provider pins appear separately from the root dependencies. A local proof can precede the public branch or publication pin.

Local scans also show previously reviewed outside declarations from the private question review when their fingerprints still match. These links are separate from the automatic score. A matching declaration can have changed upstream dependencies. Repeat the consumer check after a revision change.

The downstream action comparisons distinguish a positive transfer from an obstruction. `KGBridge.periodic_variation` matches the complete finite potential variation for the declared periodic lift. `ClockBridge.flat` excludes the historical small radial clock argument for the v40.5 vacuum. Neither result settles the material detector on a populated history.

### Ranking benchmark

From the workspace with the original private review snapshots, run

```sh
python -m research.benchmark local/research/question-review
```

The replay searches 110 questions, keeping the original limits of nine local and twelve public results. It scores a question as a hit if either list contains a declaration selected in the review. The old ranking hit 10 questions. The revised ranking hit 20, retained the 10 previous hits and retrieved the key provider lemmas for the four packet applications. The review was used during development. This measures regression coverage on those examples, not proof accuracy or performance on unseen questions. The answer list is read only after ranking. Neither the private benchmark nor its evidence files are needed by the public workflow.

## Adding a discovery or a new question

Keep [catalog.json](catalog.json) under review. It records action scopes, aliases, a small set of hand-written descriptions and the [reviewed research inventory](../RESEARCH_QUESTIONS.md). Refresh the inventory with `python -m research.inventory` after changing the catalog. Use `kind` equal to `open` for a tracked problem or `extension` for a scope boundary. Local-only questions in ignored `local/research/extra-needs.json` use the same array format and are excluded from the public and pinned views. Each producer can also add a root `research-needs.json` file with an array like

```json
[
  {
    "id": "DM-EXAMPLE",
    "project": "LeanDarkMatterDerivation",
    "question": "Can a matched remote probe detect a persistent change?",
    "gap": "Bound the outgoing direction on one common preparation.",
    "source": "V3/SURPLUS.md",
    "topics": ["deflection", "persistence"],
    "known": ["DarkMatterReview.combinedSurplus"]
  }
]
```

Use a unique ID, an existing source file and topics from the shared alias map. Known results must belong to that owner and resolve unambiguously. A name match never closes a question. Move a closed question into the owner's results with its theorem and replace or retire the open entry. Update the aliases and regression tests when disciplines use different vocabulary.

For a new repository add its real GitHub name, checkout location and complete revision to `projects.json` and an action scope in the catalog. The coverage check reports missing public owner repositories identified by their Lean language or naming convention. A newly cloned research checkout under the standard directories also triggers the pre-proof check. Optional extra worktrees go in ignored `local/research/extra.json`, for example `{"EarlierWork":{"path":"/absolute/path","owner":"LeanDarkEnergyDerivation"}}`. Their content never enters public scans. Sibling copies of a single owner do not count as independent duplicate proofs.

## Automation

[Discovery workflow](../.github/workflows/discovery.yml) runs on the workspace default branch, hourly, on manual dispatch and on a `c19-proof-push` repository dispatch. It checks public coverage, restores the previous index, reads public source as data and uploads only the public HTML, JSON, change report and open question list. The job summary highlights changed candidates. If the cache is evicted, the next scan establishes a new baseline. Simultaneous events can coalesce. This is a latest-default-branch index, not an archive of every intermediate commit.

Each registered owner calls the same read-only workflow on pushes to main with [this caller](notify.yml.example) at `.github/workflows/c19-discovery.yml`. It compares the two event commits in that repository, searches the other public projects and posts a notice, job summary and downloadable report in the owner's Actions run. These are GitHub Actions notices. There is no personal token, external messaging service or automatic closure of a research question. If the old revision is unavailable, the job warns and produces a snapshot. Public Git fetches retry twice after a failure. On hosted Ubuntu each attempt has a 60-second limit. If a required project still cannot be fetched the scan fails, leaving the last central cache intact. Rerun the failed job after connectivity returns. Only central runs update the shared comparison cache. The central dashboard catches up on the hourly run or a manual refresh. No automation writes to providers or LeanPool.

When adding an owner, include the caller, record its reviewed revision and a disposition in `catalog.json`, and confirm that its Actions run succeeds. Use the public revision for a public question. Check private work against its own revision before publication.

Run `python -m unittest research.test_discovery`, `python test_c19.py` and `python audit/test_compare.py` for local tests.

### Downstream proof results

When a local proof extends a result already registered for a question, use the same question ID in the local mapping. After a local scan, `before` with that ID and `issues` show the additional result and its limits alongside the shared result. Both declarations appear in the owner's prior work. If the follow-up is absent from the checkout, the shared result remains available. An entry records a reviewed lead. A proof still needs to compile where it will be applied.

Use `research/applications.json` for reviewed owner results. Machine-specific checkouts can keep the same mapping in ignored `local/research/extra-applications.json`. Local additions do not override shared entries or enter public and pinned dashboards. Run the owner's verifier before inspection. Separate `ActionBridge/` consumers may place their compiled modules and pinned comparison dependencies in `.lake/action-bridge`. Inspection reads that directory without modifying the released Lake environment.

The spring result concerns a transverse chi tangent. The two-quadrature comparison is for a single exact carrier. The nonlinear estimate requires finite-interval amplitude bounds. The metric clock uses a known sampling step on a rotating background. The restriction on a vacuum carrier requires three complete chi layers and bounded Psi. Each is a scoped result and leaves more general data open.


## Independent external proof discovery

The existing `c19.py before <owner> "<goal>"` keeps its fresh owner registry
guard and now also records a separate, bounded source comparison across pinned
Mathlib, TauCeti, and verified cards on exact current official LeanPool main.
It reads only locally available Git objects: no checkout, fetch, dependency
installation, Lean execution, or compilation. A read-only official ref query
checks freshness; if the current object is absent, the source lane is reported
NOT SEARCHED rather than silently using an old tip. Required library pins must
match the exact official manifest, existing package checkout and applicable
owner pins.

Report `local/research/preflight/<owner>-external.json` gives source coverage,
immutable revision/blob/path/declaration links, exact source signature and
lexical context, imports, attribution/license and related/incompatible flags.
The cache is separate from the owner index, keyed by source blob and parser
version; source revision/card provenance is attached fresh, never inferred
from a stale cache. Default per-source path and byte limits mean this is a
partial search: read the count of actually searched files, refine the goal,
and inspect the complete exact theorem type. Do not automatically import a
dependency or assert proof equivalence, novelty, or empirical applicability
from a source match.

For a retrospective, the coordinator can use `python -X utf8 -m
research.external_retrospective prepare --workspace <existing-workspace>
--pool <configured-existing-pool> --output <new-isolated-queue.json>` to
enumerate the exact current registered owner paths and accepted-card metadata.
`batch --queue <queue> --kind owner|card --target <name-or-slug> --cursor 0
--files 8 --output <new-isolated-batch.json>` produces source statements,
lexical declared imports and reference hints for a bounded file batch. Move
the cursor only after accounting for skipped files. Queue preparation on the
current official base is metadata-only; no claim of full-corpus completion.
Already-used imports are kept separate from candidate substitutions. A
reduction is countable only after its exact imported theorem is applicable
and the original public statement compiles unchanged in the owner and
LeanPool comparison. Experimental/unfinished owner lanes are separate from
accepted-card scope. Refresh the queue if the official base or registry
advances. No new compiler/cache or source clone is permitted.
