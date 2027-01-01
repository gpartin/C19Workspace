"""Render the reviewed public research register. Never reads private worktrees."""
from research.index import APPLICATIONS, BOOK, BASE, PROJECTS, validate_needs, historical_results, historical_report
import re


def render():
    review, needs = BOOK["review"], BOOK["needs"]
    if set(review) != set(PROJECTS):
        raise ValueError("Review every project when changing the registry")
    validate_needs(needs, {n: {q["source"] for q in needs if q["project"] == n} for n in review})
    count = sum(q["kind"] == "open" for q in needs)
    results = BOOK["reviewed_results"]
    if not results.keys() <= {q["id"] for q in needs}:
        raise ValueError("Review references an unknown research ID")
    answered = sum(r["status"] == "answered in scope" for r in results.values())
    out = ["# Research questions across C19 repositories", "",
           f"Reviewed {len(review)} repositories. The register contains **{count} tracked questions** "
           f"and **{len(needs)-count} possible extensions**.", "",
           f"**{answered} answered in scope, {len(results)-answered} partial, "
           f"{len(needs)-len(results)} without a reviewed application here.** "
           "The categories below describe how each question entered the register. "
           "The proof links describe progress on the pinned revisions. An entry without a proof link "
           "means the review has no linked application. Search results alone never close an item.", "",
           "Links record the reviewed revisions. The [live workflow](https://github.com/gpartin/C19Workspace/actions/workflows/discovery.yml) "
           "searches current public branches, including additional owner questions in research-needs.json. "
           "Matches require review. To revise this list, edit [the catalog](research/catalog.json) "
           "and run `python -m research.inventory`.", "",
           "| Repository | Tracked | Extensions |", "|---|---:|---:|"]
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
            key = q["id"]
            label = "Tracked" if q["kind"] == "open" else "Extension"
            sections += ["", f"- [{key}]({url}) · {label} · **{q['question']}**"]
            if key in results:
                r = results[key]
                if r["status"] not in ("answered in scope", "partial") or r["line"] < 1:
                    raise ValueError("Invalid review for " + key)
                decl, scope, limit = APPLICATIONS[key]
                link = f"{root}/blob/{rev}/{r['path']}#L{r['line']}"
                sections += [f"  **{r['status'].capitalize()}.** [`{decl}`]({link}) "
                             f"{scope} {limit}"]
            else:
                sections += ["  " + q["gap"]]
    historical = historical_results()
    if historical:
        sections += ["", "## Historical verified derivations (not current acceptance)",
                     "These separate immutable records do not alter the current question or proof counts.",
                     *historical_report(historical)]
    return "\n".join(out + sections) + "\n"


if __name__ == "__main__":
    (BASE / "RESEARCH_QUESTIONS.md").write_text(render(), encoding="utf8", newline="\n")
