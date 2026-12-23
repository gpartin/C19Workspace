"""Read-only regression check against the accepted LeanPool branch.

Review every existing proof/metadata file touched by a proposed port. This
is intentionally separate from the mathematical build/lint checks.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess


def git(root: Path, *args: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(root), *args])


def base_ref(root: Path) -> str:
    """Use only a remote which actually points at the official LeanPool."""
    for remote in ("upstream", "origin"):
        try:
            url = git(root, "remote", "get-url", remote).decode().strip()
        except subprocess.CalledProcessError:
            continue
        if url.lower().removesuffix(".git").rstrip("/").endswith(
            ("github.com/leanpool/lean-pool", "github.com:leanpool/lean-pool")
        ):
            return f"{remote}/main"
    raise ValueError("Fetch the official LeanPool main and supply --review-base REF")


def changed_existing(root: Path, base: str) -> tuple[str, dict[str, str]]:
    sha = git(root, "rev-parse", "--verify", f"{base}^{{commit}}").decode().strip()
    try:
        git(root, "merge-base", "--is-ancestor", sha, "HEAD")
    except subprocess.CalledProcessError as exc:
        raise ValueError(
            f"HEAD is not based on reviewed LeanPool {sha}; merge/rebase the "
            "official main into the proposed branch before regenerating the port."
        ) from exc
    raw = git(root, "diff", "--name-status", "-z", "--no-renames", sha, "--", "LeanPool")
    fields = raw.decode("utf-8").split("\0")
    touched = {}
    for status, path in zip(fields[0::2], fields[1::2]):
        if status == "A":
            continue
        if path.endswith((".lean", ".yaml")) and not path.endswith("/Imports.lean"):
            touched[path] = status
    return sha, touched


def check(root: Path, base: str | None, review_file: Path | None) -> None:
    sha, touched = changed_existing(root, base or base_ref(root))
    if not touched:
        print(f"LeanPool review guard: no existing reviewed files changed at {sha}")
        return
    if review_file is None:
        lines = "\n".join(f"  {s} {p}" for p, s in sorted(touched.items()))
        raise ValueError(
            f"Review existing LeanPool files before submission (base {sha}):\n{lines}\n"
            "Supply --review-file JSON with the full base SHA and a changes "
            "mapping from each path to its specific old/new proof comparison."
        )
    receipt = json.loads(review_file.read_text(encoding="utf-8"))
    if receipt.get("base") != sha:
        raise ValueError("Review receipt must name the exact accepted base SHA")
    explained = receipt.get("changes", {})
    missing = [
        path for path in sorted(touched)
        if not isinstance(explained.get(path), str)
        or len(explained[path].strip()) < 20
    ]
    if missing:
        raise ValueError("Missing specific review rationale for: " + ", ".join(missing))
    print(f"LeanPool review guard: {len(touched)} existing reviewed files explicitly reconciled at {sha}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pool", type=Path, required=True)
    parser.add_argument("--review-base")
    parser.add_argument("--review-file", type=Path)
    args = parser.parse_args()
    try:
        check(args.pool.resolve(), args.review_base, args.review_file)
    except (ValueError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
