"""Build-matrix selection and disposable Lake locks for C19Core candidates."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parent
CORE = "C19Core"
COMPANIONS = {
    "LeanKleinGordonDerivation": "Bridge",
    "LeanRedShiftDerivation": "Bridge",
    "LeanMaxwellDerivation": "Packets",
    "LeanSchrodingerDerivation": "Packets",
}


def revision(value):
    if not re.fullmatch(r"[0-9a-f]{40}", value):
        raise ValueError(f"Expected a full Git revision, got {value!r}")
    return value


def remote_manifest(name, commit, directory="."):
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", name):
        raise ValueError(f"Unexpected GitHub repository name {name!r}")
    path = (Path(directory) / "lake-manifest.json").as_posix()
    return json.loads(subprocess.check_output(
        ["gh", "api", "-H", "Accept: application/vnd.github.raw+json",
         f"repos/gpartin/{name}/contents/{path}?ref={revision(commit)}"],
        text=True, encoding="utf-8",
    ))


def packages(manifest):
    entries = {entry["name"]: entry for entry in manifest["packages"]}
    if len(entries) != len(manifest["packages"]):
        raise ValueError("Duplicate package name in the Lake manifest")
    return entries


def git_pins(manifest):
    return {name: revision(entry["rev"]) for name, entry in packages(manifest).items()
            if entry["type"] == "git"}


def consumer_entries(item):
    name, spec = item
    entries = []
    for directory in (".", COMPANIONS.get(name)):
        if directory is None:
            continue
        pins = git_pins(remote_manifest(name, spec["commit"], directory))
        if CORE in pins:
            label = name if directory == "." else f"{name}/{directory}"
            entries.append(dict(name=name, commit=spec["commit"], directory=directory,
                                label=label))
    return entries


def plan(candidate):
    lock = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
    candidate = revision(candidate or lock["projects"][CORE]["commit"])
    core = dict(name=CORE, commit=candidate, directory=".", label=CORE)
    items = [(name, spec) for name, spec in lock["projects"].items()
             if name != CORE and spec["lane"] == "shared"]
    with ThreadPoolExecutor(max_workers=4) as pool:
        consumers = [entry for entries in pool.map(consumer_entries, items) for entry in entries]
    if not consumers:
        raise ValueError("No C19Core consumers found in the shared-lane manifests")
    print(f"Candidate {candidate}. {len(consumers)} consumer packages.")
    return candidate, dict(include=[core, *consumers])


def prepare(directory, core, candidate):
    toolchain = directory / "lean-toolchain"
    owner_toolchain = toolchain if toolchain.is_file() else directory.parent / toolchain.name
    if owner_toolchain.read_text().strip() != (core / "lean-toolchain").read_text().strip():
        raise ValueError("The Core candidate and consumer declare different Lean toolchains")
    path = directory / "lake-manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    candidate_deps = git_pins(json.loads((core / path.name).read_text(encoding="utf-8")))
    consumer_deps = git_pins(manifest)
    differences = {name: (consumer_deps.get(name), pin) for name, pin in candidate_deps.items()
                   if consumer_deps.get(name) != pin}
    if differences:
        raise ValueError(f"Core dependency changes require a coordinated lock update: {differences}")
    entry = packages(manifest)[CORE]
    if entry["url"].removesuffix(".git").lower() != "https://github.com/gpartin/c19core":
        raise ValueError("Unexpected C19Core repository URL")
    print(f"Testing {CORE} {entry['rev']} -> {revision(candidate)} in {directory}")
    # Keep inputRev aligned with the owner's lakefile. Change only the resolved
    # Git object used by this disposable checkout, as a lockfile canary.
    entry["rev"] = candidate
    path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    if owner_toolchain != toolchain:
        # Elan inherits from the parent, but Mathlib's cache reads this file locally.
        toolchain.write_bytes(owner_toolchain.read_bytes())


def confirm(directory, candidate):
    path = directory / "lake-manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    package_dir = directory / manifest["packagesDir"] / CORE
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=package_dir,
                                   text=True).strip()
    if packages(manifest)[CORE]["rev"] != revision(candidate) or head != candidate:
        raise ValueError(f"Lake did not use C19Core {candidate}. Checked out {head}.")
    print(f"Confirmed Core {head} after build")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    selection = commands.add_parser("plan")
    selection.add_argument("--candidate", default="")
    selection.add_argument("--output", type=Path, required=True)
    patch = commands.add_parser("prepare")
    patch.add_argument("directory", type=Path)
    patch.add_argument("core", type=Path)
    patch.add_argument("candidate")
    check = commands.add_parser("confirm")
    check.add_argument("directory", type=Path)
    check.add_argument("candidate")
    args = parser.parse_args()
    if args.command == "plan":
        candidate, matrix = plan(args.candidate)
        workspace = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                            text=True).strip()
        with args.output.open("a", encoding="utf-8") as output:
            print(f"candidate={candidate}\nworkspace={revision(workspace)}", file=output)
            print("matrix=" + json.dumps(matrix, separators=(",", ":")), file=output)
    elif args.command == "prepare":
        prepare(args.directory, args.core, args.candidate)
    else:
        confirm(args.directory, args.candidate)


if __name__ == "__main__":
    main()
