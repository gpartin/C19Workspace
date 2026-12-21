"""Run the LeanPool submission gates for any C19 derivation project.

Usage: python -X utf8 leanpool_precheck.py --pool PATH --project C19LightDeflection
The pool checkout must already contain the proposed port. This command does not
copy files or modify either repository.
"""

import argparse
import os
from pathlib import Path
import subprocess
import sys


def run(root: Path, *args: str) -> None:
    print("+", " ".join(args), flush=True)
    env = dict(os.environ, PYTHONUTF8="1", PYTHONPATH=str(root / "python"))
    subprocess.run(args, cwd=root, env=env, check=True)


def modules_for(project: Path, name: str) -> list[str]:
    modules = []
    for path in sorted(project.rglob("*.lean")):
        if path.name in {"Challenge.lean", "Imports.lean"}:
            continue
        suffix = path.relative_to(project).with_suffix("")
        modules.append("LeanPool." + name + "." + ".".join(suffix.parts))
    if not modules:
        raise ValueError(f"No Lean modules under {project}")
    modules.append("LeanPool." + name)
    return modules


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pool", required=True, type=Path)
    parser.add_argument("--project", required=True)
    args = parser.parse_args()
    root = args.pool.resolve()
    project = root / "LeanPool" / args.project
    if not (root / "lakefile.toml").is_file() or not project.is_dir():
        parser.error("Expected a LeanPool checkout with the named project")

    # These gates caught separate failures on the C19 lensing PR. A successful
    # lake build alone does not run the declaration documentation linter.
    run(root, sys.executable, "scripts/project-indexes.py", "--module", "--check")
    run(root, "lake", "build", f"LeanPool.{args.project}.Imports")
    run(root, "lake", "env", "lean", "--run", "scripts/ci/lint-project.lean",
        *modules_for(project, args.project))
    run(root, "lake", "exe", "lint-style", "LeanPool")
    run(root, sys.executable, "-m", "lean_pool.quality", "--repo", str(root),
        "--static-only")
    print(f"LeanPool precheck passed for {args.project}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
