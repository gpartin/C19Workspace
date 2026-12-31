"""Optional type and dependency overlay, only for trusted local Lean installations."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

from research.sources import BASE, LOCAL, DOWNSTREAM, PROJECTS, EXTRAS, checkout, snapshot


def digest(files):
    return hashlib.sha256(json.dumps({f: s for f, s in files.items() if not f.endswith((".md", ".py"))},
                                      sort_keys=True).encode()).hexdigest()


def paths(root):
    yield root / ".lake/build/lib/lean"
    cfg = root / ".lake/package-overrides.json"
    if cfg.exists():
        for dep in json.loads(cfg.read_text(encoding="utf-8-sig"))["packages"]:
            if dep.get("type") == "path":
                yield root / dep["dir"] / ".lake/build/lib/lean"
    for child in (root / ".lake/packages").glob("*"):
        yield child / ".lake/build/lib/lean"


def collect(name):
    if PROJECTS.get(EXTRAS.get(name, {}).get("owner", name), {}).get("lane") == "experimental":
        raise ValueError("Experimental source is indexed as data only; use its pinned owner CI")
    root = checkout(name)
    sha, files, dirty = snapshot(name, "local")
    roots = list(paths(root))
    for folder in DOWNSTREAM:
        if (root / folder / 'lake-manifest.json').exists():
            roots.extend(paths(root / folder))
    # The action comparison imports pinned sources under the V1 toolchain.
    # Its build directory is isolated from the released Lake package.
    comparison = root / ".lake/action-bridge"
    if "ActionBridge/Equivalence.lean" in files and comparison.is_dir():
        roots.append(comparison)
    compiled = {}
    for file in files:
        if not file.endswith(".lean") or file == "lakefile.lean":
            continue
        mod = file[:-5].replace("/", ".")
        obj = roots[0] / Path(file).with_suffix(".olean")
        if file.startswith("ActionBridge/") and comparison in roots:
            obj = comparison / Path(file).with_suffix(".olean")
        folder, _, local_file = file.partition("/")
        if folder in DOWNSTREAM and local_file:
            mod = mod.removeprefix(folder + ".")
            obj = root / folder / ".lake/build/lib/lean" / Path(local_file).with_suffix(".olean")
        if file.startswith("V3/") and name == "LeanDarkMatterDerivation":
            mod = mod[3:]
            obj = root / "V3/.lake" / (mod + ".olean")
        if obj.exists() and re.fullmatch(r"[a-zA-Z0-9_'.]+", mod) and "Audit" not in mod:
            compiled[mod] = file
    if not compiled:
        print(name, "no local objects, retaining source status")
        return
    if name == "LeanDarkMatterDerivation":
        roots = [root / "V3/.lake", *roots, *paths(checkout("LeanLensingDerivation"))]
    tmpl = (BASE / "research/Inspect.lean.in").read_text(encoding="utf8")
    driver = tmpl.replace("-- IMPORTS", "\n".join("import " + m for m in sorted(compiled)))
    driver = driver.replace("-- MODULES", ", ".join(map(json.dumps, compiled)))
    folder = LOCAL / "objects"
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder) as d:
        src = Path(d) / "Extract.lean"
        out = Path(d) / "results.jsonl"
        src.write_text(driver, encoding="utf8")
        env = dict(os.environ, C19_REPORT=str(out), LEAN_NUM_THREADS="2",
                   LEAN_PATH=os.pathsep.join(dict.fromkeys(str(p) for p in roots if p.is_dir())))
        subprocess.run(["lean", str(src)], cwd=root, env=env, check=True)
        entries = [json.loads(line) for line in out.read_text(encoding="utf8").splitlines()]
        if digest(snapshot(name, "local")[1]) != digest(files):
            raise RuntimeError("Sources changed during inspection")
        result = {"digest": digest(files), "commit": sha, "modules": compiled,
                  "dirty": sorted(dirty), "entries": entries}
        tmp = Path(d) / "index.json"
        tmp.write_text(json.dumps(result, ensure_ascii=False), encoding="utf8")
        tmp.replace(folder / (name + ".json"))
        print(name, len(compiled), "modules,", len(entries), "compiled theorem types", flush=True)


def overlay(name, files):
    path = LOCAL / "objects" / (name + ".json")
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf8"))
    if data["digest"] != digest(files):
        return {}
    return {(data["modules"][m], n): (t, a, refs) for m, n, t, a, refs in data["entries"]}
