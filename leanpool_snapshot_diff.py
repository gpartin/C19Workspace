"""Compare current accepted LeanPool blobs against the locked review snapshot."""
import argparse
import json
from pathlib import Path
import subprocess


def read_tree(root: Path, ref: str, entries: list[dict]) -> dict[str, str]:
    paths = sorted({p for c in entries for p in (c["card"], c["entry"], c["entry"] + ".lean")})
    data = subprocess.check_output(
        ["git", "-C", str(root), "ls-tree", "-r", "-z", "--full-tree", ref, "--", *paths]
    )
    result = {}
    for line in data.split(b"\0"):
        if not line:
            continue
        info, path = line.split(b"\t", 1)
        _, kind, sha = info.decode().split(" ")
        if kind == "blob":
            result[path.decode()] = sha
    return result


def changes(old: dict, new: dict) -> dict:
    return {p: ("added" if p not in old else "deleted" if p not in new else "changed")
            for p in sorted(old.keys() | new.keys()) if old.get(p) != new.get(p)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pool", required=True, type=Path)
    parser.add_argument("--ref", default="origin/main")
    parser.add_argument("--snapshot", type=Path,
                        default=Path(__file__).with_name("leanpool_review_snapshot_20261223.json"))
    args = parser.parse_args()
    snapshot = json.loads(args.snapshot.read_text(encoding="utf-8"))
    now = read_tree(args.pool, args.ref, snapshot["cards"])
    delta = changes(snapshot["files"], now)
    for path, status in delta.items():
        print(status, path)
    print(f"{len(now)} accepted files; {len(delta)} differences from {snapshot['leanpool_commit']}")
    return int(bool(delta))


if __name__ == "__main__":
    raise SystemExit(main())
