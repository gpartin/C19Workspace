"""Reconstruct and compare the C19 publication sources without a LeanPool checkout."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import c19


def check(ok, why):
    if not ok:
        raise ValueError(why)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def lf(path):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    return data if data.endswith(b"\n") else data + b"\n"


def lean_path(name):
    check(re.fullmatch(r"(?:[A-Za-z0-9_]+/)*[A-Za-z0-9_]+\.lean", name), name)
    return Path(name)


def publication_lock():
    """Read the frozen publication build's pins, independent of the active lane."""
    root = c19.HERE / "publication-build"
    toolchain = (root / "lean-toolchain").read_text(encoding="utf8").strip()
    manifest = json.loads((root / "lake-manifest.json").read_text(encoding="utf8"))
    entries = [entry for entry in manifest["packages"] if entry["name"] == "mathlib"]
    check(len(entries) == 1, "historical publication must pin exactly one Mathlib")
    entry = entries[0]
    check(entry["type"] == "git" and
          re.fullmatch(r"[0-9a-f]{40}", entry["rev"]) and
          entry["inputRev"] == entry["rev"],
          "historical publication Mathlib pin is not an immutable full revision")
    check(bool(toolchain), "historical publication toolchain is empty")
    return toolchain, entry["rev"]


def plans():
    toolchain, mathlib = publication_lock()
    seen = set()
    lock = json.loads((c19.HERE / "publication.json").read_text(encoding="utf8"))
    check(len(lock) == 9, "incomplete publication map")
    for project, name in lock.items():
        check(name in c19.PROJECTS and name not in seen, f"duplicate or unknown owner {name}")
        seen.add(name)
        pin = c19.HISTORICAL["projects"][name]
        owner = c19.dependency(name, pin)
        c19.check_pin(owner, pin)
        manifest = owner / "publication/sources.json"
        spec = json.loads(manifest.read_text(encoding="utf8"))
        check(spec["repository"] == name and spec["project"] == project, name)
        check(spec["toolchain"] == toolchain and spec["mathlib"] == mathlib, name)
        yield owner, spec


def render(owner, spec, out):
    patch = lf(owner / "publication/edition.diff")
    check(digest(patch) == spec["patch"], "publication patch changed")
    files = {}
    for entry in spec["modules"]:
        name = entry["file"]
        target = out / lean_path(name)
        check(name.startswith(f"LeanPool/{spec['project']}/"), name)
        check(not target.exists(), f"duplicate publication file {target}")
        inp = entry["source"]
        raw = b"" if inp is None else lf(owner / lean_path(inp))
        check(digest(raw) == entry["input"], f"changed native source {owner}/{inp}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        files[name] = entry
    for line in patch.splitlines():
        if line.startswith((b"--- a/", b"+++ b/")):
            check(line[6:].decode() in files, "unexpected patch path")
    subprocess.run(["git", "-c", "core.autocrlf=false", "apply", "--unidiff-zero",
                    "--whitespace=error", "-"], cwd=out, input=patch, check=True)
    for name, entry in files.items():
        check(digest((out / name).read_bytes()) == entry["output"], f"source mismatch {name}")
    return files


def assemble(dest, sources, pool=None):
    check(not dest.exists(), "choose a new output directory")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        out = Path(tmp) / "publication"
        out.mkdir()
        files = {}
        for owner, spec in sources:
            entries = render(owner, spec, out)
            files.update(entries)
            print(spec["project"], len(entries), "modules verified")
        paths = {x.relative_to(out).as_posix() for x in out.rglob("*") if x.is_file()}
        check(set(files) == paths, "unexpected output files")
        imports = []
        for name, entry in sorted(files.items()):
            text = (out / name).read_text(encoding="utf8")
            for imp in re.findall(r"(?m)^(?:public |meta )?import (LeanPool\.[\w.]+)", text):
                check(imp.replace(".", "/") + ".lean" in files, f"missing dependency {imp}")
            if pool is not None:
                check(lf(pool / name) == (out / name).read_bytes(), f"pool differs at {name}")
            if entry["role"] == "proof":
                imports.append("public import " + name[:-5].replace("/", "."))
        (out / "C19Publication.lean").write_bytes(("module\n\n" + "\n".join(imports) + "\n").encode())
        for name in ["lakefile.toml", "lean-toolchain", "lake-manifest.json"]:
            (out / name).write_bytes(lf(c19.HERE / "publication-build" / name))
        out.rename(dest)
    print("Verified", len(files), "files with", len(imports), "implementation modules.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["assemble"])
    parser.add_argument("destination", type=Path)
    parser.add_argument("--pool", type=Path, help="Optional local comparison checkout, read only")
    args = parser.parse_args()
    assemble(args.destination.resolve(), list(plans()), args.pool)


if __name__ == "__main__":
    main()
