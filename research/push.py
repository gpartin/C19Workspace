"""Read-only per-push report. No credentials or upstream code execution."""
import os
import re
from subprocess import CalledProcessError

from research.cli import changes, save_dashboard
from research.index import PROOFS, build, encode, label, publish
from research.parse import parse
from research.sources import LOCAL, MIRROR, PROJECTS, git, refresh, snapshot


def revision(name, sha):
    if not re.fullmatch("[0-9a-f]{40}", sha):
        raise ValueError("Expected a full Git commit")
    if not git(MIRROR / name, "rev-list", "-1", "refs/heads/catalog").decode().strip() == sha:
        git(MIRROR / name, "fetch", "--quiet", "--no-tags", "--depth=1",
            f"https://github.com/gpartin/{name}.git", sha)


def baseline(name, before):
    if before == "0" * 40:
        return {"rows": []}
    revision(name, before)
    _, files, _ = snapshot(name, "public", before)
    return {"rows": [
        {"key": name + "/" + path + "#" + r["name"],
         "fingerprint": label(r["context"] + "\n" + r["signature"] + "\n" + r["tokens"])}
        for path, text in files.items() if path.endswith(".lean")
        for r in parse(text)[1]
    ]}


def main():
    owner, name = os.environ["GITHUB_REPOSITORY"].split("/")
    if owner != "gpartin" or name not in PROJECTS:
        raise ValueError("Only registered public owners can trigger discovery")
    after, before = os.environ["GITHUB_SHA"], os.environ["C19_BEFORE"]
    refresh()
    revision(name, after)
    try:
        prior = baseline(name, before)
    except CalledProcessError:
        prior = None
        print("::warning::Previous commit unavailable. Reporting a snapshot without a change comparison.")
    d = build("public", prior, pushed=(name, after))
    publish(LOCAL / "public.json.gz", encode(d))
    report = f"# Push in {name}\n\n{before} to {after}\n\n"
    if prior is None:
        report += "Previous commit unavailable. Change and removal counts unknown.\n"
    else:
        report += changes(d)
    publish(LOCAL / "public-changes.md", report.encode())
    save_dashboard(d)
    modified = sum(bool(r["change"]) and r["kind"] in PROOFS for r in d["rows"])
    questions = [n["id"] for n in d["needs"] if n["alerts"]]
    if prior is not None:
        print(f"::notice title=C19 discovery::{name} · {modified} new or changed theorem and lemma declarations. "
              f"Candidate questions: {', '.join(questions) or 'none'}.")


if __name__ == "__main__":
    main()
