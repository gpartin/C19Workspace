"""Discovery, pre-proof reports, and release-safe snapshots."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

from research import compiler, relevance
from research.index import PROOFS, encode, generate, load, publish, rank, topics, historical_results, historical_report
from research.sources import BASE, LOCAL, PROJECTS, EXTRAS, refresh


def card(d, r):
    p = d["projects"][r["project"]]
    flags = [r["status"]]
    if r["negative"]:
        flags.append("possible obstruction")
    if r["private"]:
        flags.append("private")
    if p["dirty"] or p["lane"] == "local":
        flags.append("working tree")
    return (f"- [{r['name']}]({r['url']}) | {r['project']} @ {p['sha'][:10]} | {', '.join(flags)}\n"
            f"  {r['summary']}\n  {r['action']} | {r['module']}"
            + ("\n  Scope: " + r["boundary"] if r["boundary"] else ""))


def before(d, target, goal, top=6):
    need = next((n for n in d["needs"] if n["id"].lower() == goal.lower()), None)
    if need and need["project"] != target:
        raise ValueError("This problem belongs to " + need["project"])
    historical = historical_results(goal)
    gap = need["gap"] if need else "\n".join(item["next"] for item in historical)
    question = need["question"] if need else goal
    tags = need["topics"] if need else topics(question)
    rows = [dict(r) for r in d["rows"]]
    idf = relevance.weights(rows)
    project = d["projects"].get(target, dict(sha="new project", handoffs=[], lean="", scope="", dependencies={}))
    report = [f"# Proof discovery for {target}", "", question, "",
              f"View: {d['mode']}. {len(d['projects'])} checkouts. Target {project['sha']}.",
              "Concepts: " + ", ".join(tags)]
    if historical:
        report += ["", "## Existing historical proofs — separate from current acceptance", *historical_report(historical)]
    report += ["", "## Existing results in this project"]
    for hand in project["handoffs"]:
        report.append(f"- {hand['file']} requires {hand['project']} @ {hand['required']}. "
                      + ("Revision present. Check local edits." if hand['match'] else
                         "Revision differs from this snapshot. Do not substitute the branch tip."))
    if need and need.get("application"):
        app = need["application"]
        report += [app["scope"], app["limit"]]
    if need and need.get("local_followup"):
        followup = need["local_followup"]
        report += ["", "**Local follow-up**", followup["scope"], followup["limit"], ""]
    known = list(need["prior"] if need else [])
    ranked = rank(rows, question, tags, gap=gap, idf=idf, limit=len(rows), proofs=True)
    for hit in ranked:
        r = rows[hit["id"]]
        if r["project"] == target and r["id"] not in known:
            known.append(r["id"])
        if len(known) >= top:
            break
    report.extend([card(d, rows[i]) for i in known] or (["No matching declaration in this checkout snapshot; exact verified current owner proof is linked above." if any(item.get("current_sources") for item in historical) else "No current candidate found; the exact historical proof is linked above."] if historical else ["No candidate found. This is not a nonexistence proof."]))
    report.extend(["", "## Other providers and compatibility checks"])
    matches = rank(rows, question, tags, target, top, True, True, gap=gap, idf=idf)
    for hit in matches:
        r = rows[hit["id"]]
        source = d["projects"][r["project"]]
        checks = []
        if project["lean"] != source["lean"]:
            checks.append("different Lean toolchain")
        if not (source["scope"].startswith("v40.5") and project["scope"].startswith("v40.5")):
            checks.append("action equivalence unconfirmed")
        pin = project["dependencies"].get(r["project"])
        if pin != source["sha"]:
            checks.append("dependency revision differs" if pin else "no matching manifest pin")
        if source["dirty"] or source["lane"] == "local":
            checks.append("unreleased checkout")
        checks.append("compare preparation, observables, units and quantifiers")
        report += [card(d, r), "  Match: " + ", ".join(hit["reason"]),
                   "  Review: " + ", ".join(checks),
                   "  " + " ".join((r["type"] or r["context"] + " " + r["signature"]).split())[:500]]
    if not matches:
        report.append("No external match. Try another formulation.")
    report += ["", "## Counterexamples and scope limits"]
    negatives = [rows[h["id"]] for h in ranked
                 if rows[h["id"]]["negative"]][:4]
    report.extend([card(d, r) for r in negatives] or ["No indexed obstruction found."])
    report += ["", "## Missing implication", gap if gap else
               "Unclassified goal. State exactly which conclusion does not follow from the nearest results.",
               "", "## Required decision before new proof work",
               "Record import, generalize, or prove only the missing implication. Cite the provider revision, "
               "check its full type in the consumer with #check, then compile the proposed application. "
               "An object type or search hit alone cannot certify compatibility."]
    return "\n".join(report)


def changes(d):
    changed = [r for r in d["rows"] if r["change"] and r["kind"] in PROOFS]
    report = [f"# {d['mode'].title()} discovery update", "",
              f"{len(changed)} new or modified theorem headers or proofs. {len(d['removed'])} declarations absent.",
              "These are candidates. The consumer still has to check the assumptions.", ""]
    for n in d["needs"]:
        hits = n["alerts"]
        if hits:
            report += [f"## {n['id']} · {n.get('kind', 'open')} · {n['question']}", n["gap"]]
            report.extend(card(d, d["rows"][h["id"]]) for h in hits)
    if d["removed"]:
        report += ["## Removed or renamed"] + ["- " + k for k in d["removed"]]
    return "\n".join(report)


def save_dashboard(d):
    import base64
    output = LOCAL / (d["mode"] + ".html")
    html = (BASE / "research/dashboard.html").read_text(encoding="utf8")
    publish(output, html.replace("__DATA__", base64.b64encode(encode(d)).decode()).encode())
    print("Dashboard", output)


def main(argv):
    p = argparse.ArgumentParser(prog="c19.py")
    p.add_argument("command", choices=["scan", "search", "before", "impact", "issues", "dashboard", "inspect", "coverage"])
    p.add_argument("terms", nargs="*")
    p.add_argument("--mode", default="local", choices=["public", "pinned", "local"])
    p.add_argument("--refresh", action="store_true", help="fetch public default branches without checkout")
    p.add_argument("--limit", type=int, default=8)
    p.add_argument("--cached", action="store_true")
    p.add_argument("--inventory", type=Path, help="paginated GitHub user repository list JSON")
    args = p.parse_args(argv)
    command = args.command
    if command == "coverage":
        if not args.inventory:
            p.error("Supply --inventory")
        entries = json.loads(args.inventory.read_text(encoding="utf-8-sig"))
        actual = {r["name"] for r in entries if not r.get("fork") and not r.get("private")
                  and (r.get("language") == "Lean" or re.fullmatch("Lean[A-Z].*", r["name"]))}
        if not actual:
            p.error("Empty Lean owner inventory")
        # GitHub repository names are case-insensitive, while the workspace
        # registry keeps Lean project names in their local CamelCase form.
        # Compare by GitHub's case-insensitive identity so a repository such
        # as `leanhiggsderivation` matches `LeanHiggsDerivation`.
        registered = {name.casefold() for name in PROJECTS}
        missing = {name for name in actual if name.casefold() not in registered}
        print("Missing owner repositories:", ", ".join(sorted(missing)) or "none")
        if missing:
            raise SystemExit(1)
        return
    if command == "inspect":
        if args.mode != "local" or not args.terms:
            p.error("inspect requires trusted local project names")
        for name in args.terms:
            if name not in PROJECTS and name not in EXTRAS:
                p.error("Unknown project " + name)
            compiler.collect(name)
        return
    if args.refresh:
        if args.mode != "public" or args.cached:
            p.error("--refresh needs --mode public without --cached")
        refresh()
    if command == "before" and (args.cached or args.mode != "local" or len(args.terms) < 2):
        p.error("before requires a fresh local scan, target project and goal or problem ID")
    if command in ("search", "impact") and not args.terms:
        p.error("Supply a search term")
    if args.limit < 1:
        p.error("Use a positive limit")
    if command == "scan" and args.cached:
        p.error("scan always refreshes")
    if command == "scan" or args.refresh:
        d = generate(args.mode)
        alerts = changes(d)
        publish(LOCAL / (args.mode + "-changes.md"), alerts.encode())
        print(alerts[:2000])
    else:
        from research.index import build
        d = load(args.mode) if args.cached or command in ("search", "dashboard", "issues", "impact") else None
        if not d:
            if args.cached:
                p.error("No cached snapshot")
            d = build(args.mode, before_only=(command == "before"))
    if command in ("scan", "dashboard"):
        save_dashboard(d)
        print(len(d["projects"]), "checkouts,", len(d["modules"]), "Lean files,",
              sum(p["count"] for p in d["projects"].values()), "theorems/lemmas,",
              sum(p["evidence"] for p in d["projects"].values()), "compiled type matches,",
              len(d["needs"]), "needs,", len(d["duplicates"]), "similar signature groups")
    if command == "before":
        unregistered = [p.name for group in ("Core", "Derivations", "Integration", "Experiments")
                        for p in (BASE.parent / group).glob("*") if (p / "lean-toolchain").exists()
                        and p.name not in PROJECTS and p.name not in EXTRAS]
        if unregistered and args.terms[0] != "NEW":
            p.error("Missing projects in registry: " + ", ".join(unregistered))
        target = args.terms[0]
        if target not in d["projects"] and target != "NEW":
            p.error("Use a registered project or NEW for a proposed derivation")
        text = before(d, target, " ".join(args.terms[1:]), args.limit)
        public = load("public")
        if public:
            text += "\n\n## Public source cross-check (last fetched snapshot)\n"
            for hand in public["projects"].get(target, {}).get("handoffs", []):
                if not hand["match"]:
                    text += f"\n- {hand['project']} needs {hand['required']}. Public snapshot has {hand['found']}.\n"
            need = next((n for n in d["needs"] if n["id"] == args.terms[1].upper()), None)
            query = need["question"] if need else " ".join(args.terms[1:])
            hits = rank(public["rows"], query, need["topics"] if need else (), target, args.limit, True, True, gap=need["gap"] if need else "", idf=relevance.weights(public["rows"]))
            text += "\n".join(card(public, public["rows"][hit["id"]]) for hit in hits)
        else:
            text += "\n\nPublic coverage unavailable. Run scan --mode public --refresh when online."
        # Existing fresh owner scan and registry guard above are unchanged.
        # Independent discovery is bounded, source-only and explicitly reports unavailable lanes.
        from research.external import before_section
        external_need = next((n for n in d["needs"] if n["id"].lower() == args.terms[1].lower()), None)
        external_query = external_need["question"] if external_need else " ".join(args.terms[1:])
        external_text, external_evidence = before_section(
            target, d["projects"].get(target, {}).get("sha"), external_query,
            args.limit, BASE, LOCAL, PROJECTS,
            json.loads((BASE / "projects.json").read_text(encoding="utf8")))
        text += "\n\n" + external_text
        publish(LOCAL / "preflight" / (target + "-external.json"),
                json.dumps(external_evidence, ensure_ascii=False, indent=2).encode("utf8"))
        path = LOCAL / "preflight" / (target + ".md")
        publish(path, text.encode())
        print(text, "\n\nSaved", path)
    if command == "issues":
        for n in d["needs"]:
            print(n["id"], n.get("kind", "open"), n["project"], n["question"], "\n ", n["gap"])
            if n.get("application"):
                a = n["application"]
                print(" Owner result:", d["rows"][a["id"]]["name"], a["scope"], a["limit"])
            if n.get("local_followup"):
                a = n["local_followup"]
                print(" Local follow-up:", d["rows"][a["id"]]["name"], a["scope"], a["limit"])
            for h in n["matches"][:3]:
                print("   ", d["rows"][h["id"]]["name"], h["reason"])
    if command in ("search", "impact"):
        q = " ".join(args.terms)
        historical = historical_results(q) if command == "search" else []
        if historical:
            print("\n".join(historical_report(historical)))
        hits = rank(d["rows"], q, limit=args.limit)
        if command == "impact":
            hits = [h for h in hits if d["rows"][h["id"]]["name"].casefold() == q.casefold()]
        if not hits:
            print("No current source match in", args.mode, "snapshot. Historical evidence is linked above." if historical else "snapshot. Try a fresh scan or c19.py archive.")
        for h in hits:
            r = d["rows"][h["id"]]
            print(card(d, r))
            if command == "search":
                print(" ", (r["type"] or r["context"] + "\n" + r["signature"]).strip())
            else:
                counts = Counter(d["rows"][i]["project"] for i in r["usedBy"])
                print(" Direct references (object or lexical):", dict(counts))
                print(" Owner questions:", [n["id"] for n in d["needs"] if r["id"] in n["prior"]])
                print(" Reviewed references:", [n["id"] for n in d["needs"] if r["id"] in n.get("reviewed", [])])
                print(" Candidate problems:", [n["id"] for n in d["needs"]
                      if any(x["id"] == r["id"] for x in n["matches"])])
                for i in r["usedBy"][:args.limit]:
                    print(" ", d["rows"][i]["name"], d["rows"][i]["status"])
