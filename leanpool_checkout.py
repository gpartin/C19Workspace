"""One configured local LeanPool review checkout and a cross-process lease.

No command here clones, creates a worktree, resets, downloads, or pushes.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import time
import uuid


LEASE_ENV = "C19_LEANPOOL_REVIEW_LEASE"


def state_dir() -> Path:
    # Same location from every C19Workspace checkout on this machine/account.
    return Path.home() / ".c19workspace"


def git(root: Path, *args: str) -> str:
    return subprocess.check_output(
        ["git", "-C", str(root), *args], text=True, stderr=subprocess.DEVNULL
    ).strip()


def validate_pool(path: Path) -> Path:
    root = path.expanduser().resolve(strict=True)
    if not (root / "lakefile.toml").is_file() or not (root / "LeanPool").is_dir():
        raise ValueError("Expected an existing LeanPool checkout; do not clone a new one")
    if Path(git(root, "rev-parse", "--show-toplevel")).resolve() != root:
        raise ValueError("Configured path must be the LeanPool worktree root")
    urls = [git(root, "remote", "get-url", r) for r in git(root, "remote").splitlines()]
    if not any(u.lower().rstrip("/").removesuffix(".git").endswith(
        ("github.com/leanpool/lean-pool", "github.com:leanpool/lean-pool")
    ) for u in urls):
        raise ValueError("Configured checkout must have the official LeanPool remote")
    return root


def configured_pool(requested: Path | None = None) -> Path:
    config = state_dir() / "leanpool-review.json"
    try:
        raw = json.loads(config.read_text(encoding="utf-8"))
        path = Path(raw["checkout"])
    except FileNotFoundError as exc:
        raise ValueError(
            "No shared LeanPool checkout configured. Ask the workspace maintainer to run "
            "c19.py leanpool configure --pool EXISTING_CHECKOUT. Do not clone."
        ) from exc
    root = validate_pool(path)
    if requested is not None and requested.expanduser().resolve() != root:
        raise ValueError(f"Alternate LeanPool checkout rejected. Use configured checkout: {root}")
    return root


def configure(path: Path) -> Path:
    root = validate_pool(path)
    directory = state_dir()
    directory.mkdir(parents=True, exist_ok=True)
    config = directory / "leanpool-review.json"
    try:
        with config.open("x", encoding="utf-8") as f:
            json.dump({"checkout": str(root)}, f, indent=2)
            f.write("\n")
    except FileExistsError:
        if configured_pool() != root:
            raise ValueError("Shared checkout already configured. Do not replace it from a candidate task.")
    return root


def try_lock(f) -> bool:
    try:
        if os.name == "nt":
            import msvcrt
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except (BlockingIOError, PermissionError):
        return False
    except OSError as exc:
        # Windows reports EACCES/EDEADLK for an occupied byte lock.
        import errno
        if exc.errno in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
            return False
        raise


def unlock(f) -> None:
    if os.name == "nt":
        import msvcrt
        f.seek(0)
        msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
    else:
        import fcntl
        fcntl.flock(f.fileno(), fcntl.LOCK_UN)


@contextmanager
def lease(root: Path, wait: float = 0):
    if not math.isfinite(wait) or wait < 0:
        raise ValueError("Wait must be finite and nonnegative")
    root = configured_pool(root)
    lock_path = state_dir() / "leanpool-review.lock"
    descriptor = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o600)
    with os.fdopen(descriptor, "r+b", buffering=0) as f:
        inherited = os.getenv(LEASE_ENV)
        if inherited:
            # Only a child of an active guarded job may reuse its lease.
            f.seek(1)
            try:
                info = json.loads(f.read())
            except (ValueError, OSError):
                info = {}
            if info.get("token") != inherited or info.get("checkout") != str(root):
                raise ValueError("Stale or invalid inherited review lease; retry through the shared gate")
            if try_lock(f):
                unlock(f)
                raise ValueError("Inherited review lease is no longer held; retry through the shared gate")
            yield inherited
            return
        deadline = time.monotonic() + wait
        while not try_lock(f):
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise ValueError("Shared LeanPool checkout is busy. Queue this candidate and retry; do not clone.")
            time.sleep(min(0.25, remaining))
        token = uuid.uuid4().hex
        try:
            f.seek(0)
            f.write(b" " + json.dumps({"token": token, "checkout": str(root), "pid": os.getpid()}).encode())
            f.truncate()
            yield token
        finally:
            f.seek(1)
            f.truncate()
            unlock(f)


def verify_cache(root: Path) -> None:
    """Fail before Lake can download a missing dependency or build a new Mathlib."""
    manifest = json.loads((root / "lake-manifest.json").read_text(encoding="utf-8"))
    packages = root / manifest.get("packagesDir", ".lake/packages")
    for item in manifest["packages"]:
        if item.get("type") != "git":
            continue
        package = packages / item["name"]
        if not package.is_dir():
            raise ValueError(f"Shared dependency {item['name']} missing; repair the shared cache, do not download")
        try:
            revision = git(package, "rev-parse", "HEAD")
        except subprocess.CalledProcessError as exc:
            raise ValueError(f"Shared dependency {item['name']} is not a Git checkout") from exc
        if revision != item["rev"]:
            raise ValueError(f"Shared dependency {item['name']} revision mismatch; repair the shared cache")
    if not (packages / "mathlib/.lake/build/lib/lean/Mathlib.olean").is_file():
        raise ValueError("Shared Mathlib build missing; repair the existing shared cache before precheck")
    toolchain = (root / "lean-toolchain").read_text(encoding="utf-8").strip()
    installed = subprocess.check_output(["elan", "toolchain", "list"], text=True)
    if toolchain not in {line.split()[0] for line in installed.splitlines() if line.strip()}:
        raise ValueError(f"Required Lean toolchain {toolchain} is not installed; repair the shared environment")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    setup = sub.add_parser("configure", help="Select one existing checkout (maintainer only)")
    setup.add_argument("--pool", required=True, type=Path)
    sub.add_parser("status", help="Show the configured checkout and its current branch")
    run = sub.add_parser("run", help="Execute one port-preparation job under the exclusive lease")
    run.add_argument("--wait", type=float, default=0, help="Seconds to wait for the checkout")
    run.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    try:
        if args.action == "configure":
            print("Shared LeanPool checkout:", configure(args.pool))
        else:
            root = configured_pool()
            if args.action == "status":
                print("Shared LeanPool checkout:", root)
                print("HEAD:", git(root, "rev-parse", "HEAD"))
                try:
                    with lease(root):
                        print("Review lease: available")
                except ValueError as exc:
                    print(exc)
            else:
                command = args.command[1:] if args.command[:1] == ["--"] else args.command
                if not command:
                    parser.error("Specify a port-preparation command after --")
                with lease(root, args.wait) as token:
                    if git(root, "status", "--porcelain", "--untracked-files=normal"):
                        raise ValueError("Shared review checkout has uncommitted work. Preserve it before switching branches.")
                    verify_cache(root)
                    return subprocess.run(
                        command, cwd=root, env=dict(os.environ, **{LEASE_ENV: token})
                    ).returncode
    except (ValueError, OSError, KeyError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
