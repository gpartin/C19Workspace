# Working on C19

Read projects.json first. Pin every dependency by full Git revision. Never edit a
historical proof in place or silently change its action. Compare statements and
their assumptions before switching a consumer. Test the complete compiled
environment and keep sector-specific theorems in their own repositories.
Keep local proofs, receipts, caches, and submission drafts out of this repository.
The LeanPool integration is a downstream copy. It has no upstream write step.

## Registry and research catalog changes

After changing `projects.json` or `research/catalog.json`, run
`python -X utf8 -m research.inventory` and include any generated changes to
`RESEARCH_QUESTIONS.md` in the same commit. This applies to revision-only pin
updates as well as adding projects. Before publishing, run all registry CI
checks: `python -X utf8 test_c19.py`,
`python -X utf8 -m unittest research.test_discovery`,
`python -X utf8 audit/test_compare.py`, `python -X utf8 c19.py clone --dry-run`,
and `python -X utf8 c19.py new LeanExample --dry-run`.

Before promoting a C19Core pin, require the downstream build workflow and
the registry workflow to pass on the proposed workspace revision. Preserve
the older Core pins referenced by consumer manifests.

Before regenerating any port, fetch the current **official** LeanPool main and
merge/rebase it into the proposed downstream branch (never reset owner work).
Run leanpool_review_guard.py against that exact accepted base. For each changed
existing Lean file or YAML card, record the specific old/new proof comparison
in a review receipt; the gate rejects an outdated base or an unreviewed edit.
Do not treat unchanged theorem names as proof-source parity: preserve reviewer
refactors and optimizations as well as theorem types. Backport reviewer changes
to the owner repositories and re-run their verification before a new port.
Before submitting a LeanPool content update for any C19 derivation, run
`python -X utf8 leanpool_precheck.py --pool <LeanPool checkout> --project <LeanPool module>`
against the exact proposed port. Require a passing import-index check, project
build, challenge/submission pair check, declaration lint, style lint, and
repository static quality check. Use `--full-pool` when the checkout has a
complete LeanPool build cache to run the whole-pool quality audit. A successful
`lake build` alone is not a submission precheck. Re-run after every change
to the PR branch.

## Required before starting any Lean proof or derivation

Run proof discovery before designing a new proof, adding a lemma, restarting
an open stage, or proposing that a mathematical result is missing. Repeat on
a changed goal, checkout, source revision or handoff. From C19Workspace use

```sh
python -X utf8 c19.py before <owner-repository> "<precise goal or registered problem ID>"
```

Use the real owner repository name, including `leanrhdetivation` for LeanRHDerivation.
Read the generated `local/research/preflight/<owner-repository>.md` and the
provider sources, including counterexamples. Review the public snapshot for
newer work with `python -X utf8 c19.py scan --mode public --refresh` when
online, then `python -X utf8 c19.py search "<goal>" --mode public`. If offline,
record the coverage gap. A missing checkout or failed search does not show a
theorem is absent. Register new repositories and run the check again.

Before writing a proof, record in the working plan the closest declarations,
their exact revisions and whether to import, generalize or prove a missing
implication. Check the action, field types, units, background, quantifiers,
history, readout and limiting assumptions. Use `#check` and compile an actual
application in the receiving environment before claiming reuse. A shared
keyword, a name gloss, cached object or similar statement is only a lead.
Never combine separate existential witnesses as one history without proof.

After a result, update relevant open questions and counterexamples, rerun
the owner audit, refresh local discovery, check downstream consumers with
`python -X utf8 c19.py impact <qualified-name>`, and pin any changed
dependency explicitly. Keep LeanPool downstream and independent. Discovery
adds no dependency to a proof library. Preserve all existing project-specific
instructions, historical proof boundaries and framework locks.
