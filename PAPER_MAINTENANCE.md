# C19 paper version maintenance

[`paper_registry.json`](paper_registry.json) is the single workspace-level paper
catalog. It tracks one Zenodo concept DOI per preprint family, including its
latest verified immutable version DOI. This does not change the proof pins in
`projects.json`, institutional acceptance, paper license, or software citation.

## Pilot: four existing preprints

The initial audit dated 25 December 2026 mapped 18 concept DOI families to 19
public proof repositories. Gravity and C19FieldSectors share one paper; the
Bell/exclusion results share one paper family under LeanBellDerivation. Do not
create extra DOI families for those mappings. The pilot is restricted to the
four older editions marked `revision_required`: Dirac, Klein–Gordon/Schrödinger,
optical metric, and ordered pulse shifts. Timebox the review to the agreed test
scope; do not turn it into an open-ended publication queue.
The six older-record decisions at the initial baseline were:

| Existing version DOI | Decision | Reason |
|---|---|---|
| [Dirac 24444104](https://doi.org/10.5281/zenodo.24444104) | Revision required; publication pending | Archived action pins B=1197; current native action and scoped results materially differ. |
| [KG/Schrödinger 25028151](https://doi.org/10.5281/zenodo.25028151) | Revision required; publication pending | Nonlinear finite-horizon shadowing and calibrated tail/readout results. |
| [Optical metric 25305648](https://doi.org/10.5281/zenodo.25305648) | Revision required; publication pending | Material clock reconstruction, timing ambiguity, conditional radar and local return. |
| [Ordered pulses 25306923](https://doi.org/10.5281/zenodo.25306923) | Revision required; publication pending | Native action equivalence and material pickup/radial rate identifiability. |
| [Gravity/FieldSectors 24899715](https://doi.org/10.5281/zenodo.24899715) | Keep current edition | Reorganization and wrapper reuse preserve archived main declarations. |
| [Gauge 25253249](https://doi.org/10.5281/zenodo.25253249) | Keep current edition | Regional operational charge packages already-archived pointwise continuity; no substantive new accepted conclusion. |

The pilot revisions were subsequently published and verified on 25 December 2026:
[Dirac 3.0.0](https://doi.org/10.5281/zenodo.25644359),
[KG/Schrödinger 2.0](https://doi.org/10.5281/zenodo.25644362),
[optical metric 1.1.0](https://doi.org/10.5281/zenodo.25644363), and
[ordered pulses 1.1.0](https://doi.org/10.5281/zenodo.25644365). The existing concept DOI
for each remains unchanged; the old editions are preserved in `prior_versions`.
Gravity/FieldSectors and Gauge retained their prior editions.

No pending revision is listed as published until its public version DOI and
receipt are verified. The existing version DOI remains the citation target.

Review the previous PDF and its stated action, theorem assumptions, conclusions,
limitations and exact source. Compare to the accepted LeanPool result and the
original owner's verified revision. A material addition, correction or change to
the mathematical claim, underlying action, scope or assumptions may warrant a new
edition. Import/path cleanup, theorem renaming, proof refactors preserving the
claim, code-only releases and experiments not yet part of the verified result do
not by themselves require a new paper. Keep pending LeanPool work distinguishable
from merged work, and do not describe formal verification as experimental or
journal validation. A missing source pin remains `missing`; never infer an old
paper's source commit from current owner or workspace main.

## Finished proof release and independent review

A completed owner proof and its independent LeanPool acceptance are separate milestones. Once the scoped owner proof has passed its own build and verification gates on public `main`, the approved release may include its public preprint and exact verified Zenodo DOI, owner repository citation, website research note, and research-first social distribution. Do not wait for LeanPool review solely to release an otherwise finished owner package. Record the exact archived source, proof scope and review limitations; set a submitted paper's `review_status` to `submitted_not_accepted` until the actual downstream review and merge are verified. For a finished proof not yet submitted, use `owner_verified_not_submitted`, an exact verified owner source pin, and an empty `leanpool_references` list; state the scope and proof verification evidence in its review note rather than inventing a PR. Active experiments or incomplete R&D are not finished releases. A paper publication or a public owner build does not change an accepted-project count or imply journal peer review or empirical validation. Reconcile the downstream acceptance and any reviewer changes separately after they occur.

## Publish and reconcile an approved revision

1. Record the old version DOI, concept DOI, title/version, license, publication
   date, exact source pins and file hashes; retain the old published artifact.
   Prepare the revised PDF and its editable source with claim boundaries and
   appropriate credit. Verify the PDF, theorem evidence and revision pins.
2. Create a **new version** of the existing Zenodo record, not a new concept
   DOI and not an in-place replacement of the old immutable edition. Preserve
   prior versions and record the version-specific DOI from the published receipt.
   Confirm the concept DOI remains the same, the new version is public, its
   metadata matches, and the downloaded PDF/source checksums match the receipt.
3. In the existing registry row, append the old edition to `prior_versions`
   (copy `version_doi`, `title`, `version`, `publication_date`, `license`,
   `source_pins`, `source_pin_status`, `leanpool_references`, `file_checksums`;
   keep the old claim note if useful). Replace the latest edition fields only
   with published receipt values and verified source references; leave concept
   DOI and repository mapping unchanged. `version: null` means Zenodo did not
   supply a version label. `source_pin_status: missing` means no exact owner
   commit was verified for that edition; keep `source_pins: []` rather than
   substituting main or the most recent proof. `current` marks assessed paper
   scope, not proof of physics; `submitted_not_accepted` preserves pending submission status and `owner_verified_not_submitted` identifies a finished pinned owner release before submission.
4. Keep the original paper PDF/source and the new version's archive accessible
   through their immutable Zenodo links. Sync the public paper archive and the
   owners' README/CITATION.cff references after the new edition is verified. For
   a paper-specific citation, use `https://doi.org/<version_doi>` (exact edition);
   for a stable concept/latest discovery link use `https://doi.org/<concept_doi>`.
   Preserve software-specific citation metadata and source pins: a new paper
   does not implicitly release or modify the Lean source. Do not publish drafts,
   local paths, credentials, or receipt files in this registry.
5. Update `checked_utc` with the time of the actual receipt verification. Run:

   ```sh
   python -X utf8 validate_paper_registry.py
   python -X utf8 -m unittest test_paper_registry
   ```

   This is an optional, offline, read-only structural validator. It rejects
   duplicate concept/version DOI mappings and mutable source-pin URLs. It does
   not fetch DOI records, establish remote acceptance or change code. Revisit
   the pilot after the four editions; decide whether the effort justifies a
   broader or recurring review before adding automation or mandatory CI.

The registry's `leanpool_references` are provenance leads (PRs or collection
links), not a claim that every linked item is merged or that a floating main URL
is an immutable source reference. The `source_pins` field is reserved for full
40-character owner revisions associated with the exact paper edition. Several
legacy papers lack verified pins and are deliberately flagged.
