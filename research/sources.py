"""Read Git snapshots without checking out or executing a provider's code."""
import concurrent.futures
import json
import os
from pathlib import Path
import re
import subprocess
import time

DOWNSTREAM = ("Packets", "Bridge")
MANIFESTS = tuple(f"{folder}/lake-manifest.json" for folder in DOWNSTREAM)
BASE = Path(__file__).resolve().parents[1]
LOCAL = BASE / "local" / "research"
PROJECTS = json.loads((BASE / "projects.json").read_text(encoding="utf8"))["projects"]
MIRROR = LOCAL / "sources"
EXTRA_FILE = LOCAL / "extra.json"
EXTRAS = json.loads(EXTRA_FILE.read_text(encoding="utf8")) if EXTRA_FILE.exists() else {}
for alias, entry in EXTRAS.items():
    if alias in PROJECTS or not re.fullmatch("[A-Za-z0-9_-]+", alias) or entry["owner"] not in PROJECTS:
        raise ValueError(f"Invalid extra checkout {alias}")


def git(repo, *args):
    cmd = ["git", "--no-optional-locks", "-c", "core.safecrlf=false", "-C", str(repo)]
    if args[0] != "fetch":
        return subprocess.check_output([*cmd, *args])
    # Use Git's transport timeout so it can release its own locks before retry.
    cmd.extend(["-c", "http.lowSpeedLimit=1", "-c", "http.lowSpeedTime=45", *args])
    # A connection can stall before Git's low-speed timer starts. Bound the
    # entire fetch process group on the hosted Ubuntu runner as well.
    if os.getenv("GITHUB_ACTIONS") == "true" and os.getenv("RUNNER_OS") == "Linux":
        cmd = ["timeout", "--kill-after=5s", "60s", *cmd]
    for attempt in range(3):
        try:
            return subprocess.check_output(cmd)
        except subprocess.CalledProcessError:
            if attempt == 2:
                raise
            print(f"Retrying public fetch of {repo.name} after attempt {attempt + 1}", flush=True)
            time.sleep(2 ** attempt)


def checkout(name):
    if name in EXTRAS:
        root = Path(EXTRAS[name]["path"]).resolve()
        if not (root / ".git").exists():
            raise ValueError(f"Missing extra checkout {name}")
        return root
    root = BASE.parent.resolve()
    path = (root / PROJECTS[name]["path"]).resolve()
    if root not in path.parents or path.name != name:
        raise ValueError(f"Unexpected location for {name}")
    return path


def fetch(name):
    if name not in PROJECTS or not re.fullmatch(r"[A-Za-z0-9_-]+", name):
        raise ValueError(name)
    target = MIRROR / name
    url = f"https://github.com/gpartin/{name}.git"
    if not target.exists():
        target.mkdir(parents=True)
        git(target, "init", "--bare", "-q")
    if not (target / "HEAD").is_file() or target.is_symlink():
        raise ValueError(f"Invalid mirror {target}")
    git(target, "fetch", "--quiet", "--no-tags", "--depth=1", url, "+HEAD:refs/heads/catalog")
    return name, git(target, "rev-parse", "refs/heads/catalog").decode().strip()


def refresh():
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for name, sha in pool.map(fetch, PROJECTS):
            print(name, sha, flush=True)


def listing(repo, ref):
    entries = git(repo, "ls-tree", "-rz", ref).decode().split("\0")
    return {path: head.split()[2] for entry in entries if entry
            for head, path in [entry.split("\t", 1)]
            if head.startswith("100") and eligible(path)}


def eligible(path):
    return (path.endswith((".lean", ".md")) or
            path in (*MANIFESTS, "lean-toolchain", "lake-manifest.json", "research-needs.json", "V3/verify.py")) and not any(
                part.startswith(".") or part in ("build", "node_modules") for part in Path(path).parts)


def snapshot(name, mode, revision=None):
    repo = MIRROR / name if mode == "public" else checkout(name)
    ref = PROJECTS[name]["commit"] if mode == "pinned" else ("HEAD" if mode == "local" else "refs/heads/catalog")
    if revision is not None:
        if mode != "public" or not re.fullmatch("[0-9a-f]{40}", revision):
            raise ValueError("Invalid public revision")
        ref = revision
    sha = git(repo, "rev-parse", ref + "^{commit}").decode().strip()
    blobs = listing(repo, sha)
    dirty = set()
    if mode == "local":
        diff = git(repo, "diff", "--name-only", "--no-renames", "-z", sha).decode()
        extra = git(repo, "ls-files", "--others", "--exclude-standard", "-z").decode()
        dirty = {path for path in (diff + extra).split("\0") if path and eligible(path)}
    wanted = [f for f in blobs if f not in dirty]
    payload = "".join(blobs[f] + "\n" for f in wanted).encode()
    data = subprocess.check_output(["git", "-C", str(repo), "cat-file", "--batch"], input=payload)
    files = {}
    pos = 0
    for f in wanted:
        end = data.index(b"\n", pos)
        oid, kind, length = data[pos:end].split()
        if oid.decode() != blobs[f] or kind != b"blob":
            raise ValueError(f"Unexpected object {name}/{f}")
        pos = end + 1
        files[f] = data[pos:pos + int(length)].decode("utf-8-sig", errors="replace")
        pos += int(length) + 1
    for f in dirty:
        path = repo / f
        if path.is_file() and not path.is_symlink() and repo in path.resolve().parents:
            files[f] = path.read_text(encoding="utf-8-sig", errors="replace")
    return sha, files, dirty


if __name__ == "__main__":
    refresh()
