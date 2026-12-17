"""Compare compiled C19 migrations. No network access or LeanPool dependency."""
import argparse
import collections
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ALLOWED = {"Quot.sound", "Classical.choice", "propext"}
KEYS = ("old33", "old35", "current")


def modules(key):
    return (HERE / (key + ".modules")).read_text().splitlines()


def export(key, target, lean):
    """LEAN_PATH must already expose the corresponding pinned project builds."""
    names = modules(key)
    if any(not re.fullmatch(r"[A-Za-z0-9_.]+", m) for m in names):
        raise ValueError("Invalid module name")
    header = "".join("import " + m + "\n" for m in names)
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "Inspect.lean"
        template = (HERE / "Export.lean.in").read_text(encoding="utf8")
        if key != "old33":
            bridge = (HERE / "Instances.lean.in").read_text(encoding="utf8")
            template = template.replace("-- INSTANCE_CHECKS", bridge).replace(
                "let adjusted := info.type", "let adjusted := replaceInstances env info.type")
        src.write_bytes((header + template).encode())
        listing = Path(tmp) / "modules.txt"
        listing.write_bytes(("\n".join(names) + "\n").encode())
        dest = (target / (key + ".jsonl")).resolve()
        env = dict(os.environ, C19_MODULES=str(listing), C19_EXPORT=str(dest))
        subprocess.run([lean, "-s65536", src], env=env, check=True)
    read(target, key)


def read(path, key):
    """The exporter reports every module, including those without declarations."""
    found = set()
    items = collections.defaultdict(list)
    with (path / (key + ".jsonl")).open(encoding="utf8") as src:
        for line in src:
            row = json.loads(line)
            if len(row) == 1:
                if row[0] in found:
                    raise ValueError("Duplicate module " + row[0])
                found.add(row[0])
                continue
            mod, name, kind, params, ty, axioms, unsafe, adjusted = row
            if mod not in found or kind == "axiom" or set(axioms) - ALLOWED:
                raise ValueError("Unexpected module or axiom in " + name)
            if "?" in ty:
                raise ValueError("Inspect unclosed type " + name)
            items[mod].append((name, kind, params, ty, sorted(axioms), unsafe, adjusted))
    if found != set(modules(key)):
        raise ValueError("Coverage mismatch " + repr(found ^ set(modules(key))))
    print(key, len(found), "modules,", sum(map(len, items.values())), "compiled entries")
    return items


def normalize(s):
    # Lean names private constants using the owning module. Keep their namespace.
    return re.sub(r"_private\.[A-Za-z0-9_.]+?\.\d+\.", "_private.", s)


def select(index, module, short):
    matches = [item for item in index[module]
               if item[0] == short or item[0].endswith("." + short)]
    if len(matches) != 1:
        raise ValueError(f"{module}.{short} has {len(matches)} candidates")
    return matches[0]


# These five definitions were made public in the reviewed owner libraries.
# Translate only these exact private names, including references in dependents.
EXPOSED = (
    "LeanEinstein.FlatClock.RunningBody.W",
    "LeanEinstein.c19AxisSwap",
    "LeanEinstein.Stage2.CorkscrewMaxwell.h",
    "LeanEinstein.Stage2.CorkscrewMaxwell.F",
    "LeanEinstein.Stage2.CorkscrewMaxwell.shift",
)


def published(text):
    text = normalize(text)
    for public in EXPOSED:
        private = "_private." + public
        if text == private:
            return public
        text = text.replace('c"' + private + '"[', 'c"' + public + '"[')
    return text


def fingerprint(row, bridge=False, visibility=False):
    name, kind, params, raw, axioms, unsafe, adjusted = row
    ty = adjusted if bridge else raw
    canonical = published if visibility else normalize
    data = json.dumps([canonical(name), kind, params, canonical(ty), unsafe])
    return hashlib.sha256(data.encode()).hexdigest()


def compare(folder):
    old = read(folder, "old33")
    other = read(folder, "old35")
    if old.keys() & other.keys():
        raise ValueError("Repeated old module")
    old.update(other)
    new = read(folder, "current")
    failed = []
    counted = collections.Counter()
    handled = set()
    with (HERE / "migration.csv").open(encoding="utf8") as f:
        mapping = list(csv.DictReader(f))
    if len(mapping) != 2978:
        raise ValueError("Incomplete migration mapping")
    with (folder / "checked.csv").open("w", encoding="utf8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["original", "current", "type_before", "type_after",
                    "bridged_before", "bridged_after", "axioms_before", "axioms_after", "result"])
        for r in mapping:
            a = select(old, r["before_module"], r["name"])
            b = select(new, r["after_module"], r["name"])
            pair = (r["before_module"], a[0])
            if pair in handled:
                raise ValueError("Duplicate mapping " + repr(pair))
            handled.add(pair)
            issues = []
            match = next((label for bridge, visibility, label in (
                (False, False, "direct"), (True, False, "instance bridge"),
                (False, True, "visibility"), (True, True, "visibility + instance bridge")
            ) if fingerprint(a, bridge, visibility) == fingerprint(b, bridge, visibility)), "")
            if not match:
                issues.append("signature")
            if a[4] != b[4]:
                issues.append("axioms")
            if a[5] != "false" or b[5] != "false":
                issues.append("unsafe")
            result = "+".join(issues) or match
            w.writerow([a[0], b[0], fingerprint(a), fingerprint(b),
                        fingerprint(a, True), fingerprint(b, True), " ".join(a[4]), " ".join(b[4]), result])
            counted[(r["before_repo"], result)] += 1
            if issues:
                failed.append((a[0], result))
    print("Named declarations", len(handled), "by repository", dict(counted))
    if failed:
        raise ValueError(f"{len(failed)} differences, first ten {failed[:10]}")
    print("All mapped compiled signatures and foundation sets agree.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=(*KEYS, "compare"))
    parser.add_argument("directory", type=Path)
    parser.add_argument("--lean", default="lean")
    args = parser.parse_args()
    args.directory.mkdir(parents=True, exist_ok=True)
    if args.task == "compare":
        compare(args.directory)
    else:
        export(args.task, args.directory, args.lean)
