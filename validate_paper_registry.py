"""Read-only structural checks for the C19 paper version registry.

A pass validates registry consistency, not the paper's claims or remote DOI resolution.
"""
from __future__ import annotations
import argparse
from datetime import date, datetime
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
DOI = re.compile(r"10\.5281/zenodo\.[1-9]\d*")
PIN = re.compile(r"https://github\.com/gpartin/([A-Za-z0-9_.-]+)/tree/[0-9a-f]{40}")
STATUSES = {"current", "revision_required", "submitted_not_accepted", "owner_verified_not_submitted"}


def validate(data):
    errors = []
    concepts, versions, owners = set(), set(), set()
    if data.get("schema_version") != 1:
        errors.append("unsupported registry schema")
    try:
        if datetime.fromisoformat(data["checked_utc"]).utcoffset() is None:
            raise ValueError("timezone required")
    except (KeyError, TypeError, ValueError):
        errors.append("checked_utc must be a timezone-aware ISO datetime")
    papers = data.get("papers")
    if not isinstance(papers, list) or not papers:
        return errors + ["papers must be a nonempty list"], set(), set()
    for paper in papers:
        if not isinstance(paper, dict):
            errors.append("paper entry is not an object")
            continue
        c = paper.get("concept_doi", "")
        if not isinstance(c, str) or not DOI.fullmatch(c):
            errors.append(f"invalid concept DOI: {c!r}")
            continue
        if c in concepts:
            errors.append(f"duplicate concept DOI: {c}")
        concepts.add(c)
        repos = paper.get("repositories")
        if not isinstance(repos, list) or not repos or any(not isinstance(x, str) or not x for x in repos):
            errors.append(f"{c}: missing/invalid repository mapping")
            repos = []
        mapped = {name.casefold() for name in repos}
        if len(mapped) != len(repos):
            errors.append(f"{c}: duplicate repository mapping")
        overlap = owners & mapped
        if overlap:
            errors.append(f"{c}: duplicate repository mapping across families: {sorted(overlap)}")
        owners |= mapped
        if paper.get("review_status") not in STATUSES:
            errors.append(f"{c}: unknown review status")
        if paper.get("review_status") == "owner_verified_not_submitted":
            if paper.get("leanpool_references") != []:
                errors.append(f"{c}: unsubmitted owner release must not identify a LeanPool submission")
            if paper.get("source_pin_status") != "verified" or not paper.get("source_pins"):
                errors.append(f"{c}: unsubmitted owner release requires a verified owner source pin")
        history = paper.get("prior_versions")
        if not isinstance(history, list):
            errors.append(f"{c}: prior_versions must be a list")
            history = []
        latest_date = paper.get("publication_date", "")
        for edition in [paper, *history]:
            if not isinstance(edition, dict):
                errors.append(f"{c}: version is not an object")
                continue
            v = edition.get("version_doi", "")
            if not isinstance(v, str) or not DOI.fullmatch(v):
                errors.append(f"{c}: invalid version DOI {v!r}")
                continue
            if v in versions:
                errors.append(f"duplicate version DOI: {v}")
            versions.add(v)
            for key in ("title", "license"):
                if not isinstance(edition.get(key), str) or not edition[key].strip():
                    errors.append(f"{v}: missing {key}")
            if "version" not in edition or (edition["version"] is not None and (not isinstance(edition["version"], str) or not edition["version"].strip())):
                errors.append(f"{v}: version must be a verified label or null")
            try:
                published = date.fromisoformat(edition["publication_date"])
                if published > date.fromisoformat(latest_date):
                    errors.append(f"{v}: older edition has later publication date than current")
            except (KeyError, TypeError, ValueError):
                errors.append(f"{v}: invalid publication date")
            pins = edition.get("source_pins")
            if not isinstance(pins, list) or any(not isinstance(x, str) for x in pins):
                errors.append(f"{v}: invalid pins list")
                pins = []
            if edition.get("source_pin_status") != ("verified" if pins else "missing"):
                errors.append(f"{v}: inconsistent explicit source-pin status")
            if len(set(pins)) != len(pins):
                errors.append(f"{v}: duplicate source pin")
            for pin in pins:
                m = PIN.fullmatch(pin)
                # A paper may cite a distinct owner-repository dependency. Do not require
                # every source pin to be one of the paper's repository mappings.
                if not m:
                    errors.append(f"{v}: non-immutable source pin {pin!r}")
            checksums = edition.get("file_checksums")
            if not isinstance(checksums, dict) or not checksums:
                errors.append(f"{v}: missing file checksums")
            else:
                for name, digest in checksums.items():
                    if not isinstance(digest, str) or not re.fullmatch(r"md5:[0-9a-f]{32}|sha256:[0-9a-f]{64}", digest):
                        errors.append(f"{v}: invalid checksum for {name!r}")
    if concepts & versions:
        errors.append(f"concept/version DOI collision: {sorted(concepts & versions)}")
    return errors, concepts, owners


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--registry", type=Path, default=ROOT / "paper_registry.json")
    args = p.parse_args()
    try:
        data = json.loads(args.registry.read_text(encoding="utf-8"))
        errors, concepts, owners = validate(data)
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        p.exit(1, f"Invalid registry: {exc}\n")
    if errors:
        p.exit(1, "\n".join(errors) + "\n")
    missing = [p["version_doi"] for p in data["papers"] if p["source_pin_status"] == "missing"]
    print(f"Registry valid: {len(concepts)} DOI families, {len(owners)} mapped repositories.")
    print(f"Current editions with missing exact source pins: {len(missing)} ({', '.join(missing)})")


if __name__ == "__main__":
    main()
