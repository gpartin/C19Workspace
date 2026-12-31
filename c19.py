"""C19 checkout manager. No remote writes. Python 3.10+."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
INDEX = HERE / "inventory"
LOCK = json.loads((HERE / "projects.json").read_text())
PROJECTS = LOCK["projects"]
HISTORICAL = json.loads((HERE / "historical_pins.json").read_text())
COMPANIONS = {
    "LeanKleinGordonDerivation": ("Bridge", "LeanKleinGordonDerivation"),
    "LeanRedShiftDerivation": ("Bridge", "RedshiftLWDerivation"),
    "LeanMaxwellDerivation": ("Packets", "LeanMaxwellDerivation"),
    "LeanSchrodingerDerivation": ("Packets", "LeanSchrodingerDerivation"),
}


def dependency(name, rev):
    """Resolve only revisions explicitly reviewed in the workspace lock."""
    if PROJECTS[name]["lane"] == "experimental":
        raise ValueError("experimental project cannot be a shared dependency: " + name)
    if rev == PROJECTS[name]["commit"]:
        return source(name)
    if rev not in LOCK["dependency_pins"].get(name, []) or not re.fullmatch("[a-f0-9]{40}", rev):
        raise ValueError("dependency drift " + name)
    return HERE / "local" / "dependencies" / name / rev


def git(folder, *args):
    return subprocess.check_output(["git", "--no-optional-locks", "-C", folder, *args],
                                   text=True, encoding="utf8").strip()


def source(name):
    folder = (ROOT / PROJECTS[name]["path"]).resolve()
    if ROOT not in folder.parents or folder.name != name:
        raise ValueError("invalid checkout " + name)
    return folder


def check_pin(folder, pin):
    if not (folder / ".git").exists():
        raise ValueError(f"missing checkout {folder}")
    if git(folder, "rev-parse", "HEAD") != pin:
        raise ValueError(f"revision mismatch {folder}")
    if git(folder, "status", "--porcelain", "--untracked-files=normal"):
        raise ValueError(f"local changes in {folder}")


def checkout(name):
    p = source(name)
    sha = PROJECTS[name]["commit"]
    if not p.exists():
        p.parent.mkdir(exist_ok=True, parents=True)
        subprocess.run(["git", "clone", "--no-checkout",
                        f"https://github.com/gpartin/{name}.git", p], check=True)
        git(p, "switch", "--detach", sha)
    check_pin(p, sha)
    for rev in LOCK["dependency_pins"].get(name, []):
        q = dependency(name, rev)
        if not q.exists():
            q.parent.mkdir(exist_ok=True, parents=True)
            subprocess.run(["git", "clone", "--local", "--no-checkout", p, q], check=True)
            git(q, "switch", "--quiet", "--detach", rev)
        check_pin(q, rev)


def overrides(name, cache, companion=False):
    p = source(name)
    check_pin(p, PROJECTS[name]["commit"])
    owner_lean = (p / "lean-toolchain").read_text().strip()
    shared = PROJECTS[name]["lane"] == "shared"
    if not shared:
        raise ValueError("unsupported dependency lane")
    if owner_lean != LOCK["lean"]:
        raise ValueError("Owner toolchain differs from the shared C19 lock")
    if companion:
        folder, parent = COMPANIONS[name]
        p = p / folder
    packages = []
    manifest = json.loads((p / "lake-manifest.json").read_text())
    if companion and sum(d["type"] == "path" for d in manifest["packages"]) != 1:
        raise ValueError("expected one local parent in " + str(p))
    for d in manifest["packages"]:
        dep = d["name"]
        if companion and d["type"] == "path" and dep == parent and d["dir"] == "..":
            # Lake resolves this entry relative to the pinned parent checkout.
            continue
        if d["type"] != "git" or not re.fullmatch("[a-f0-9]{40}", d["rev"]):
            raise ValueError("unlocked dependency " + dep)
        if shared and dep == "mathlib" and d["rev"] != LOCK["mathlib"]:
            raise ValueError("different mathlib revision")
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", dep):
            raise ValueError("invalid dependency name")
        # Lake's library name differs in case from the public owner checkout.
        owner = "leanheisenbergderivation" if dep == "LeanHeisenbergDerivation" else dep
        q = dependency(owner, d["rev"]) if owner in PROJECTS else (cache / dep).resolve()
        check_pin(q, d["rev"])
        fields = {k: d[k] for k in ("name", "scope", "manifestFile", "configFile", "inherited")}
        packages.append(dict(fields, type="path", dir=q.as_posix()))
    return {"version": manifest["version"], "packages": packages}


def cache_root():
    if os.environ.get("C19_PACKAGES_ROOT"):
        return Path(os.environ["C19_PACKAGES_ROOT"]).resolve()
    local = HERE / "local/cache.txt"
    if local.exists():
        return Path(local.read_text().strip()).resolve()
    return source("C19Core") / ".lake/packages"


def link(name, dry_run=False):
    links = [(source(name), overrides(name, cache_root()))]
    if name in COMPANIONS:
        links.append((source(name) / COMPANIONS[name][0],
                      overrides(name, cache_root(), companion=True)))
    for p, data in links:
        write_link(p, data, dry_run)


def write_link(p, data, dry_run):
    f = p / ".lake/package-overrides.json"
    if f.exists() and json.loads(f.read_text()) != data:
        raise ValueError(f"existing overrides differ in {p}")
    if not dry_run and not f.exists():
        f.parent.mkdir(exist_ok=True)
        with f.open("x") as out:
            json.dump(data, out, indent=2)
    print("Checked", f)


def compare_dark_energy():
    name = "LeanDarkEnergyDerivation"
    p = source(name)
    sha = PROJECTS[name]["commit"]
    text = git(p, "show", sha + ":LeanDarkEnergy/V37Substrate.lean")
    comparison = (HERE / "comparison.lean.in").read_text()
    if text.count("namespace LeanDarkEnergy.V37Substrate") != 1:
        raise ValueError("unexpected V1 source")
    with tempfile.TemporaryDirectory(prefix="c19-action-") as tmp:
        cfg = Path(tmp) / "packages.json"
        cfg.write_text(json.dumps(overrides("C19Core", cache_root())))
        test = Path(tmp) / "ActionCheck.lean"
        test.write_text("import C19Core.Action\n" + text + "\n" + comparison, encoding="utf8")
        subprocess.run(["lake", "--packages=" + str(cfg), "env", "lean", test],
                       cwd=source("C19Core"), check=True)


def run_build(name, verify):
    cache = cache_root()
    p = source(name)
    data = overrides(name, cache)
    if verify and name in COMPANIONS:
        link(name)
    with tempfile.TemporaryDirectory(prefix="c19-") as tmp:
        cfg = Path(tmp) / "packages.json"
        cfg.write_text(json.dumps(data))
        opt = "--packages=" + str(cfg)
        env = dict(os.environ, C19_PACKAGES=str(cfg), PYTHONUTF8="1")
        env.setdefault("LEAN_NUM_THREADS", "3")
        def run(*args):
            subprocess.run(args, cwd=p, check=True, env=env)
        if not verify:
            run("lake", opt, "build")
        elif name == "LeanDarkEnergyDerivation":
            check_pin(source("C19Core"), PROJECTS["C19Core"]["commit"])
            run(sys.executable, "-B", "ActionBridge/verify.py", opt)
        elif name == "leanrhdetivation":
            run("lake", opt, "build", "LeanRHDerivation", "C19Core.Stationarity")
            run("lake", opt, "env", "lean", "-DwarningAsError=true", "Audit.lean")
        elif name in ("LeanHuygensDerivation", "LeanTeleportationDerivation", "LeanBellDerivation", "LeanBornRuleDerivation", "LeanPauliDerivation", "leanheisenbergderivation", "C19Core", "LeanGravityDerivation",
                      "LeanMuonDerivation", "LeanNewtonDerivation", "LeanEhrenfestDerivation", "LeanMaxwellDerivation",
                      "LeanYoungInterferenceDerivation", "LeanQuantumSpeedLimitDerivation", "LeanQuantumRecurrenceDerivation",
                      "LeanDarkMatterDerivation", "LeanLensingDerivation", "LeanWardIdentityDerivation"):
            run(sys.executable, "-B", "verify.py", opt)
            if name == "LeanDarkMatterDerivation":
                print("Base audit only. V3 has a separate lensing pin and V3/verify.py.")
        elif name == "LeanDiracDerivation":
            run(sys.executable, "-B", "scripts/verify_release.py")
            run("lake", opt, "build", "FieldBridge")
            run("lake", opt, "env", "lean", "FieldBridgeAudit.lean")
        elif name == "LeanGaugeDerivation":
            run(sys.executable, "-B", "verify.py")
        elif name in ("LeanRedShiftDerivation", "LeanKleinGordonDerivation", "LeanSchrodingerDerivation"):
            run(sys.executable, "-B", "scripts/verify_release.py")
            if COMPANIONS[name][0] == "Bridge":
                run(sys.executable, "-B", "Bridge/verify.py")
        elif name in ("LeanMetricDerivation", "LeanLorentzInvariance"):
            run("lake", opt, "build")
            checks = ["Audit", "Review"] if name == "LeanMetricDerivation" else [
                f"checks/Stage{i}" for i in range(1, 8)]
            if name == "LeanLorentzInvariance":
                checks.extend(["checks/LegacyVacuumSectorChecks", "checks/Aperture",
                               "checks/MaterialPickup"])
            for check in checks:
                run("lake", opt, "env", "lean", check + ".lean")
        elif name == "C19FieldSectors":
            run("lake", opt, "build", "C19FieldSectors", "LeanEinstein",
                "LeanEinstein.Corkscrew", "LeanEinstein.ApprovedLight",
                "LeanEinstein.Stage2.CorkscrewMaxwell")
            for client in ("Corkscrew", "ApprovedLight", "CorkscrewMaxwell"):
                run("lake", opt, "env", "lean", f"tools/Legacy{client}.lean")
            for stage in [1, 2]:
                run("lake", opt, "env", "lean", f"tools/Stage{stage}Audit.lean")
        else:
            raise ValueError("Use the upstream audit documented in this project's README")


def validate():
    for n, spec in PROJECTS.items():
        source(n)
        if not re.fullmatch("[a-f0-9]{40}", spec["commit"]):
            raise ValueError(n)
        if spec["lane"] not in {"shared", "submission", "placeholder", "experimental"}:
            raise ValueError("unknown project lane " + n)
        if spec["lane"] == "experimental":
            if not re.fullmatch(r"leanprover/lean4:v[0-9]+\.[0-9]+\.[0-9]+(?:-[A-Za-z0-9.-]+)?",
                                spec.get("toolchain", "")):
                raise ValueError("experimental project lacks exact toolchain " + n)
            for key in ("mathlib", "core"):
                if not re.fullmatch("[a-f0-9]{40}", spec.get(key, "")):
                    raise ValueError("experimental project lacks exact " + key + " pin " + n)
            if spec["core"] not in [PROJECTS["C19Core"]["commit"],
                                    *LOCK["dependency_pins"].get("C19Core", [])]:
                raise ValueError("experimental project uses an unregistered Core revision " + n)
    for name, revisions in LOCK["dependency_pins"].items():
        if name not in PROJECTS or not revisions or len(set(revisions)) != len(revisions):
            raise ValueError("invalid dependency pins " + name)
        for rev in revisions:
            if rev == PROJECTS[name]["commit"] or not re.fullmatch("[a-f0-9]{40}", rev):
                raise ValueError("invalid dependency revision " + name)
    for line in (INDEX / "SHA256SUMS").read_text().splitlines():
        expected, filename = line.split("  ")
        if hashlib.sha256((INDEX / filename).read_bytes()).hexdigest() != expected:
            raise ValueError("inventory changed " + filename)
    with (INDEX / "locations.csv").open(encoding="utf8") as f:
        locations = list(csv.DictReader(f))
    with (INDEX / "ownership.csv").open(encoding="utf8") as f:
        intended = list(csv.DictReader(f))
    if sorted(r["previous_source"] for r in locations) != sorted(r["pinned_source"] for r in intended):
        raise ValueError("Incomplete migration index")
    for row in locations:
        pin = HISTORICAL["projects"][row["project"]]
        if "/blob/" + pin + "/" not in row["pinned_source"]:
            raise ValueError("stale link " + row["pinned_source"])
    print("Registry and public source inventory OK")


def scaffold(name, dry_run=False):
    if not name or not re.fullmatch("Lean[A-Z][A-Za-z0-9]+", name) or name in PROJECTS:
        raise ValueError("choose a new Lean project name")
    p = ROOT / "Derivations" / name
    if p.exists() or p.is_symlink() or p.resolve().parent != ROOT / "Derivations":
        raise ValueError("existing or external destination")
    sha = PROJECTS["C19Core"]["commit"]
    print(p, sha)
    if dry_run:
        return
    funding = (HERE / ".github" / "FUNDING.yml").read_bytes()
    p.mkdir(parents=True)
    (p / "README.md").write_text(
        f"# {name}\n\n"
        "[Support independent mathematical research](https://emergentphysicslab.com/sponsor)\n",
        encoding="utf8",
    )
    (p / ".github").mkdir()
    (p / ".github" / "FUNDING.yml").write_bytes(funding)
    (p / "AGENTS.md").write_text((HERE / "research/AGENTS.in").read_text(encoding="utf8"), encoding="utf8")
    (p / "lean-toolchain").write_text(LOCK["lean"] + "\n")
    (p / ".gitignore").write_text(".lake/\n")
    (p / "lakefile.toml").write_text(
        f'name = "{name}"\ndefaultTargets = ["{name}"]\n\n[[lean_lib]]\nname = "{name}"\n'
        f'\n[[require]]\nname = "C19Core"\ngit = "https://github.com/gpartin/C19Core.git"\nrev = "{sha}"\n')
    (p / (name + ".lean")).write_text('import C19Core\n')
    subprocess.run(["git", "init", "-b", "main", p], check=True)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "research-preflight":
        from research_preflight import main as research_preflight_main
        raise SystemExit(research_preflight_main(sys.argv[2:]))
    if len(sys.argv) > 2 and sys.argv[1] == "leanpool":
        if sys.argv[2] == "precheck":
            from leanpool_precheck import main as precheck_main
            raise SystemExit(precheck_main(sys.argv[3:]))
        from leanpool_checkout import main as checkout_main
        raise SystemExit(checkout_main(sys.argv[2:]))
    if len(sys.argv) > 1 and sys.argv[1] in {
            "scan", "search", "before", "impact", "issues", "dashboard", "inspect", "coverage"}:
        from research.cli import main as research_main
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf8")
        research_main(sys.argv[1:])
        return
    a = argparse.ArgumentParser(description=__doc__, epilog="Live registry: scan, search, before, impact, issues, dashboard, inspect, coverage. Use COMMAND --help.")
    a.add_argument("command", choices=["new","compare","link","status","doctor","disk","clone","build","verify",
                                      "archive","validate","cleanup","upgrade","leanpool"])
    a.add_argument("target", nargs="?")
    a.add_argument("--dry-run", action="store_true")
    args = a.parse_args()
    cmd, target = args.command, args.target
    if cmd == "new":
        scaffold(target, args.dry_run)
        return
    if cmd == "compare":
        compare_dark_energy()
        return
    if cmd == "validate":
        validate()
        return
    if cmd == "archive":
        for fn in ["locations", "modules"]:
            with (INDEX / (fn + ".csv")).open(encoding="utf8") as f:
                for r in csv.DictReader(f):
                    if (target or "").casefold() in " ".join(r.values()).casefold():
                        print(r["project"], r.get("pinned_source", r.get("path")))
        return
    if args.dry_run and cmd not in ("link","new","clone","cleanup","upgrade"):
        a.error("dry-run applies to setup and planning commands only")
    if cmd == "leanpool":
        print((HERE / "LEANPOOL.md").read_text())
        return
    if cmd in ("disk", "cleanup"):
        print("Free GiB", round(shutil.disk_usage(ROOT).free / 2**30, 2))
        for n in PROJECTS:
            d = source(n) / ".lake/build"
            if d.is_dir():
                print(n, sum(q.stat().st_size for q in d.rglob("*") if q.is_file()) // 2**20, "MiB")
        print("Read-only inventory. No data deleted.")
        return
    if cmd == "upgrade":
        print("Target", LOCK["lean"], LOCK["mathlib"])
        for n, spec in PROJECTS.items():
            if spec["lane"] != "shared":
                print(n, spec["lane"], "retain until a separate compatibility audit passes")
        return
    if cmd in ("verify", "build") and target is None:
        a.error("specify one project")
    if target and target not in PROJECTS:
        a.error("unknown project")
    failures = 0
    for n in ([target] if target else PROJECTS):
        p = source(n)
        spec = PROJECTS[n]
        if cmd == "link":
            if spec["lane"] == "shared":
                link(n, args.dry_run)
            continue
        if cmd == "clone":
            if args.dry_run:
                print(p, spec["commit"])
                for rev in LOCK["dependency_pins"].get(n, []):
                    print(dependency(n, rev), rev)
            else:
                checkout(n)
        elif cmd in ("verify", "build"):
            if spec["lane"] != "shared":
                a.error("review the original project's release instructions")
            run_build(n, cmd == "verify")
        else:
            try:
                check_pin(p, spec["commit"])
                if cmd == "doctor" and spec["lane"] == "shared":
                    cache = cache_root()
                    overrides(n, cache)
                    if n in COMPANIONS:
                        overrides(n, cache, companion=True)
                print(n, spec["lane"], spec["commit"][:12], "OK")
            except (ValueError, subprocess.CalledProcessError) as e:
                failures += 1
                print(n, e)
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
