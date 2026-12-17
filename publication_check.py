"""Compare the kernel declarations of two built editions of the shared C19 proof sources."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

import c19
from publication import check, plans


def modules():
    result = {}
    for owner, spec in plans():
        for item in spec["modules"]:
            name = item["file"][:-5].replace("/", ".")
            check(name not in result, "duplicate " + name)
            result[name] = (spec["repository"], spec["project"], item["output"])
    return result


EQUATION = "KleinGordonFormal.potentialTangent.eq_1"


def export(folder, imports, wanted, output):
    with tempfile.TemporaryDirectory() as directory:
        tmp = Path(directory)
        driver = tmp / "Inspect.lean"
        listing = tmp / "modules.txt"
        listing.write_bytes(("\n".join(sorted(wanted)) + "\n").encode())
        code = "".join("import " + name + "\n" for name in imports)
        template = (c19.HERE / "audit/Export.lean.in").read_text(encoding="utf8")
        bridge = (c19.HERE / "audit/Dual.lean.in").read_text(encoding="utf8")
        adjustment = f'''let adjusted := if n.toString == "{EQUATION}" then
        unfoldNestedDual info.type else info.type
      if adjusted != info.type then
        unless (Lean.Kernel.isDefEq env {{}} info.type adjusted).toOption == some true do
          throwError "nested Dual expansion changed the theorem"'''
        code += template.replace("-- INSTANCE_CHECKS", bridge).replace(
            "let adjusted := info.type", adjustment)
        driver.write_bytes(code.encode())
        env = dict(os.environ, C19_MODULES=str(listing), C19_EXPORT=str(output.resolve()))
        subprocess.run(["lake", "env", "lean", "-j2", "-s65536", driver],
                       cwd=folder, env=env, check=True)


def read_export(file, wanted):
    seen = set()
    result = {}
    with file.open(encoding="utf8") as src:
        for line in src:
            row = json.loads(line)
            if len(row) == 1:
                check(row[0] not in seen, "duplicate module " + row[0])
                seen.add(row[0])
                continue
            module, name, kind, params, ty, axioms, unsafe, expanded = row
            check(module in seen and (module, name) not in result, name)
            check(kind != "axiom" and set(axioms) <= {"propext", "Classical.choice", "Quot.sound"}, name)
            check("?" not in ty, "unresolved type " + name)
            result[module, name] = (kind, tuple(params), ty, tuple(sorted(axioms)), unsafe, expanded)
    check(set(wanted) == seen, "module coverage differs: " + str(set(wanted) ^ seen))
    return result


def compare(left, right, wanted, report):
    a = read_export(left, wanted)
    b = read_export(right, wanted)
    check(a.keys() == b.keys(), "declaration coverage differs " + str(list(a.keys() ^ b.keys())[:8]))
    folded = set()
    for key in a:
        if a[key] == b[key]:
            continue
        kind, params, raw, axs, unsafe, expanded = a[key]
        check(key[1] == EQUATION and expanded and expanded == b[key][-1]
              and a[key][:2] == b[key][:2] and a[key][3:] == b[key][3:],
              "signature, safety or assumptions changed for " + str(key))
        folded.add(key)
    with report.open("x", encoding="utf8", newline="") as dest:
        writer = csv.writer(dest)
        writer.writerow(["owner", "project", "file_sha256", "module", "declaration",
                         "kind", "levels", "owner_type_sha256", "pool_type_sha256", "axioms", "unsafe", "comparison"])
        for (mod, name), (kind, params, ty, axs, unsafe, _) in sorted(a.items()):
            writer.writerow([*wanted[mod], mod, name, kind, json.dumps(params),
                             hashlib.sha256(ty.encode()).hexdigest(),
                             hashlib.sha256(b[mod, name][2].encode()).hexdigest(),
                             " ".join(axs), unsafe, "kernel Dual expansion" if (mod, name) in folded else "equal"])
    print(len(wanted), "modules,", len(a), "declarations,", sum(v[0] == "theorem" for v in a.values()),
          "theorems.", len(folded), "kernel-checked Dual expansions.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", type=Path)
    parser.add_argument("pool", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    check(not args.report.exists(), "choose a new report path")
    check(args.edition.resolve() != args.pool.resolve(), "choose independent builds")
    wanted = modules()
    for folder in [args.edition, args.pool]:
        for name, (_, _, sha) in wanted.items():
            data = (folder / (name.replace(".", "/") + ".lean")).read_bytes()
            check(hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest() == sha, name)
    with tempfile.TemporaryDirectory() as directory:
        x, y = Path(directory) / "owners.jsonl", Path(directory) / "pool.jsonl"
        export(args.edition, ["C19Publication"], wanted, x)
        export(args.pool, sorted({"LeanPool." + v[1] + ".Imports" for v in wanted.values()}), wanted, y)
        compare(x, y, wanted, args.report)


if __name__ == "__main__":
    main()
