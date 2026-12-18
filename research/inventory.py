"""Render the reviewed public research register. Never reads private worktrees."""
from research.index import BOOK, BASE, PROJECTS, validate_needs
import re


def render():
    review, needs = BOOK["review"], BOOK["needs"]
    if set(review) != set(PROJECTS):
        raise ValueError("Review every project when changing the registry")
    validate_needs(needs, {n: {q["source"] for q in needs if q["project"] == n} for n in review})
    count = sum(q["kind"] == "open" for q in needs)
    out = ["# Research questions across C19 repositories", "",
           f"Reviewed {len(review)} repositories. The register tracks **{count} open questions** "
           f"and **{len(needs)-count} possible extensions**.", "",
           "Open marks a tracked question or a stated next step. Extension marks a question suggested "
           "by the limits of a result. Neither label commits the author to a research program. "
           "A negative result can settle a question. Check the linked assumptions before reuse.", "",
           "Links record the reviewed revisions. The [live workflow](https://github.com/gpartin/C19Workspace/actions/workflows/discovery.yml) "
           "searches current public branches, including additional owner questions in research-needs.json. "
           "Matches require review. To revise this list, edit [the catalog](research/catalog.json) "
           "and run `python -m research.inventory`.", "",
           "| Repository | Open | Extensions |", "|---|---:|---:|"]
    sections = []
    for name in sorted(review, key=str.lower):
        rev = review[name]["rev"]
        note = review[name]["note"]
        qs = sorted((q for q in needs if q["project"] == name),
                    key=lambda q: (q["kind"] != "open", q["id"]))
        if not re.fullmatch("[0-9a-f]{40}", rev) or (not qs and not note):
            raise ValueError("Missing review revision or disposition for " + name)
        n = sum(q["kind"] == "open" for q in qs)
        out.append(f"| [{name}](#{name.lower()}) | {n} | {len(qs)-n} |")
        root = "https://github.com/gpartin/" + name
        sections += ["", "## " + name, "", f"[Reviewed revision {rev[:9]}]({root}/tree/{rev})"]
        if note:
            sections += ["", note]
        for q in qs:
            url = root + "/blob/" + rev + "/" + q["source"]
            sections += ["", f"- [{q['id']}]({url}) · {q['kind'].capitalize()} · **{q['question']}** {q['gap']}"]
    return "\n".join(out + sections) + "\n"


if __name__ == "__main__":
    (BASE / "RESEARCH_QUESTIONS.md").write_text(render(), encoding="utf8", newline="\n")
