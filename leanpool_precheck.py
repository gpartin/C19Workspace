"""Run the LeanPool submission gates for any C19 derivation project.

Usage: python -X utf8 leanpool_precheck.py --pool PATH --project C19LightDeflection
The pool checkout must already contain the proposed port. This command does not
copy files or leave changes in either repository.
"""

import argparse
import os
from pathlib import Path
import subprocess
import sys

from leanpool_review_guard import check as check_reviewed_base


COMBINED_IMPORT_PROJECTS = ("C19Core", "LatticeDiracDerivation")
COMBINED_IMPORT_TEST = Path(__file__).resolve().parent / "audit" / "LeanPoolCombinedImports.lean"


def run(root: Path, *args: str) -> None:
    print("+", " ".join(args), flush=True)
    env = dict(os.environ, PYTHONUTF8="1", PYTHONPATH=str(root / "python"))
    subprocess.run(args, cwd=root, env=env, check=True)


def check_public_imports(root: Path, project: str) -> None:
    if project in COMBINED_IMPORT_PROJECTS:
        run(root, "lake", "build", *(f"LeanPool.{name}.Imports" for name in COMBINED_IMPORT_PROJECTS),
            "LeanPool.C19Maxwell.Carrier")
        run(root, "lake", "env", "lean", str(COMBINED_IMPORT_TEST))
    else:
        run(root, "lake", "build", f"LeanPool.{project}.Imports")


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


def check_challenge_pair(root: Path, project: Path, name: str) -> None:
    # Lean's parser normalizes CRLF, but its challenge checker compares the
    # reconstructed LF text with the raw challenge file. Restore the exact
    # worktree bytes after the check on Windows.
    paths = [project / file for file in ("Challenge.lean", "Submission.lean")]
    originals = {path: path.read_bytes() for path in paths}
    try:
        for path, data in originals.items():
            normalized = data.replace(b"\r\n", b"\n")
            if normalized != data:
                path.write_bytes(normalized)
        run(root, sys.executable, "-m", "lean_pool.challenges", "--repo", str(root),
            "--project", name)
    finally:
        for path, data in originals.items():
            if path.read_bytes() != data:
                path.write_bytes(data)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pool", required=True, type=Path)
    parser.add_argument("--project", required=True)
    parser.add_argument("--review-base", help="Fresh official LeanPool main ref")
    parser.add_argument("--review-file", type=Path, help="Exact-base review rationale JSON")
    parser.add_argument("--full-pool", action="store_true",
                        help="build and audit all LeanPool projects (requires a full pool cache)")
    args = parser.parse_args()
    root = args.pool.resolve()
    project = root / "LeanPool" / args.project
    if not (root / "lakefile.toml").is_file() or not project.is_dir():
        parser.error("Expected a LeanPool checkout with the named project")

    if (root / ".git").exists():
        try:
            check_reviewed_base(root, args.review_base, args.review_file)
        except (ValueError, subprocess.CalledProcessError) as exc:
            parser.error(str(exc))
    else:
        print("No Git metadata: run the review guard on the real PR branch before submission.")

    # Build and validate the actual downstream LeanPool checkout. A library
    # build alone does not check the card's challenge/submission theorem list.
    run(root, sys.executable, "scripts/project-indexes.py", "--module", "--check")
    check_public_imports(root, args.project)
    check_challenge_pair(root, project, args.project)
    run(root, "lake", "env", "lean", "--run", "scripts/ci/lint-project.lean",
        *modules_for(project, args.project))
    run(root, "lake", "exe", "lint-style", "LeanPool")
    if args.full_pool:
        run(root, "lake", "build", "LeanPool")
        run(root, sys.executable, "-m", "lean_pool.validation_cache", "quality",
            "--repo", str(root))
    else:
        run(root, sys.executable, "-m", "lean_pool.quality", "--repo", str(root),
            "--static-only")
    print(f"LeanPool precheck passed for {args.project}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
