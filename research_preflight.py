"""Fail-closed local research entrypoint; never installs or fetches packages."""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import c19

CONFIG = ("lean-toolchain", "lakefile.toml", "lakefile.lean", "lake-manifest.json")


def unchanged_config(checkout: Path, pin: str) -> None:
    # The approved lock and dependency declaration must be identical. Research
    # Lean source edits are allowed; missing/changed/extra configs are not.
    tracked = set(c19.git(checkout, "ls-tree", "--name-only", pin).splitlines())
    for name in CONFIG:
        path = checkout / name
        if path.exists() != (name in tracked):
            raise ValueError(f"unregistered dependency configuration: {name}")
        if path.exists():
            expected = subprocess.check_output(["git", "-C", checkout, "show", f"{pin}:{name}"])
            if path.read_bytes().replace(b"\r\n", b"\n") != expected.replace(b"\r\n", b"\n"):
                raise ValueError(f"dependency configuration differs from the approved pin: {name}")
    if not {"lean-toolchain", "lake-manifest.json"} <= tracked:
        raise ValueError("no complete approved toolchain/manifest; use hosted CI")


def installed_compiler() -> Path:
    desired = c19.LOCK["lean"]
    if os.environ.get("ELAN_TOOLCHAIN") not in (None, "", desired):
        raise ValueError("ELAN_TOOLCHAIN overrides the shared compiler")
    home = Path(os.environ.get("ELAN_HOME", str(Path.home() / ".elan")))
    stem = desired.replace("/", "--").replace(":", "---")
    root = (home / "toolchains" / stem).resolve()
    suffix = ".exe" if os.name == "nt" else ""
    lean, lake = root / "bin" / ("lean" + suffix), root / "bin" / ("lake" + suffix)
    if not (lean.is_file() and lake.is_file()):
        raise ValueError(f"shared compiler is not installed: {desired}; use hosted CI")
    if os.environ.get("LEAN_SYSROOT") and Path(os.environ["LEAN_SYSROOT"]).resolve() != root:
        raise ValueError("LEAN_SYSROOT overrides the shared compiler")
    reported = subprocess.check_output([str(lean), "--version"], text=True, encoding="utf8")
    version = desired.rsplit(":v", 1)[-1]
    if not re.search(r"\bversion " + re.escape(version) + r"(?:,|\s|$)", reported):
        raise ValueError("installed compiler version differs from the shared lock")
    return lake


def preflight(name: str, checkout: Path, cache: Path) -> dict:
    if name not in c19.PROJECTS or c19.PROJECTS[name]["lane"] != "shared":
        raise ValueError("owner is not registered in the shared lane")
    checkout, cache = checkout.resolve(), cache.resolve()
    if Path(c19.git(checkout, "rev-parse", "--show-toplevel")).resolve() != checkout:
        raise ValueError("checkout must be the owner repository root")
    if (checkout / "lean-toolchain").read_text().strip() != c19.LOCK["lean"]:
        raise ValueError("research toolchain differs from the shared lock; use hosted CI")
    unchanged_config(checkout, c19.PROJECTS[name]["commit"])
    # A cache from a different checkout is not silently substituted.
    mathlib = (cache / "mathlib").resolve()
    alternate = checkout / ".lake" / "packages" / "mathlib"
    if alternate.exists() and alternate.resolve() != mathlib:
        raise ValueError("a separate local Mathlib directory exists; consolidate it before building")
    if not (mathlib / ".lake/build/lib/lean/Mathlib.olean").is_file():
        raise ValueError("shared Mathlib has not been built; use hosted CI")
    c19.check_pin(mathlib, c19.LOCK["mathlib"])
    manifest = json.loads((checkout / "lake-manifest.json").read_text())
    packages = []
    names = set()
    for d in manifest["packages"]:
        dep = d["name"]
        if dep in names or not re.fullmatch(r"[a-zA-Z0-9_-]+", dep):
            raise ValueError("invalid or duplicate dependency " + dep)
        names.add(dep)
        if d["type"] != "git" or not re.fullmatch(r"[a-f0-9]{40}", d["rev"]):
            raise ValueError("unlocked dependency " + dep)
        if dep == "mathlib" and d["rev"] != c19.LOCK["mathlib"]:
            raise ValueError("different Mathlib revision")
        owner = "leanheisenbergderivation" if dep == "LeanHeisenbergDerivation" else dep
        q = c19.dependency(owner, d["rev"]) if owner in c19.PROJECTS else (cache / dep).resolve()
        c19.check_pin(q, d["rev"])
        if owner in c19.PROJECTS and (q / "lean-toolchain").read_text().strip() != c19.LOCK["lean"]:
            raise ValueError("provider toolchain differs from the shared lock: " + owner)
        fields = {k: d[k] for k in ("name", "scope", "manifestFile", "configFile", "inherited")}
        packages.append(dict(fields, type="path", dir=q.as_posix()))
    if "mathlib" not in names:
        raise ValueError("no Mathlib pin in approved manifest")
    result = {"version": manifest["version"], "packages": packages}
    existing = checkout / ".lake/package-overrides.json"
    if existing.exists() and json.loads(existing.read_text()) != result:
        raise ValueError("existing overrides differ; reconcile safely before building")
    return result


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("owner")
    parser.add_argument("--checkout", type=Path, help="research checkout, defaults to registered path")
    parser.add_argument("--build", action="store_true", help="run only Lake build after preflight")
    args = parser.parse_args(argv)
    try:
        checkout = (args.checkout or c19.source(args.owner)).resolve()
        data = preflight(args.owner, checkout, c19.cache_root())
        lake = installed_compiler()
        print(f"Shared research preflight passed: {checkout} ({c19.LOCK['lean']})", flush=True)
        if args.build:
            # Explicit absolute path and complete overrides, no bare Lake.
            with tempfile.TemporaryDirectory(prefix="c19-research-") as tmp:
                cfg = Path(tmp) / "packages.json"
                cfg.write_text(json.dumps(data), encoding="utf8")
                env = dict(os.environ, PATH=str(lake.parent) + os.pathsep + os.environ.get("PATH", ""))
                subprocess.run([str(lake), "--packages=" + str(cfg), "build"], cwd=checkout, env=env, check=True)
                unchanged_config(checkout, c19.PROJECTS[args.owner]["commit"])
        return 0
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as error:
        print(f"Local research blocked: {error}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
