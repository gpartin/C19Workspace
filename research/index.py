"""Build a discovery index. Neither suggestions nor equal source text establish reuse."""
from collections import defaultdict
import gzip
import hashlib
import json
import os
import re
import tempfile
from urllib.parse import quote

from research import compiler, relevance
from research.parse import parse, NAME
from research.sources import BASE, DOWNSTREAM, MANIFESTS, PROJECTS, LOCAL, EXTRAS, checkout, snapshot

BOOK = json.loads((BASE / "research/catalog.json").read_text(encoding="utf8"))
APPLICATIONS = json.loads((BASE / "research/applications.json").read_text(encoding="utf8"))
PROOFS = ("theorem", "lemma")
SAFE = {"propext", "Quot.sound", "Classical.choice"}
BOUND = re.compile(r"\b(?:counterexample|obstruction|impossible|no go|cannot|fails|failure|no floor|negative control|no such)\b")


def words(s):
    s = re.sub(r"([a-z])([A-Z])", r"\1 \2", s)
    return re.sub(r"[\W_]+", " ", s.lower()).strip()


PATTERNS = {k: re.compile(r"\b(?:" + "|".join(re.escape(words(x)) for x in [k, *xs]) + r")\b")
            for k, xs in BOOK["aliases"].items()}


def topics(text):
    plain = words(text)
    return sorted(k for k, pattern in PATTERNS.items() if pattern.search(plain))


def historical_results(query=None):
    """Explicit immutable historical proofs, separate from current source and acceptance."""
    entries = BOOK.get("historical_results", [])
    found, seen = [], set()
    for item in entries:
        required = ("id", "name", "project", "status", "scope", "limit", "next")
        if not all(isinstance(item.get(k), str) and item[k].strip() for k in required):
            raise ValueError("Incomplete historical proof result")
        if not re.fullmatch(r"[A-Za-z0-9-]+", item["id"]) or item["id"] in seen or item["project"] not in PROJECTS:
            raise ValueError("Invalid historical proof result " + item["id"])
        seen.add(item["id"])
        if not isinstance(item.get("aliases"), list) or not all(isinstance(a, str) and words(a) for a in item["aliases"]):
            raise ValueError("Invalid historical aliases " + item["id"])
        if not isinstance(item.get("sources"), list) or not item["sources"]:
            raise ValueError("Missing historical proof links " + item["id"])
        current = item.get("current_sources", [])
        if not isinstance(current, list) or (current and not isinstance(item.get("current_scope"), str)):
            raise ValueError("Invalid current owner evidence " + item["id"])
        for source in [*item["sources"], *current]:
            if (source.get("project", item["project"]) not in PROJECTS or
                not re.fullmatch(r"[a-f0-9]{40}", source.get("rev", "")) or
                not re.fullmatch(r"(?:[A-Za-z0-9_]+/)*[A-Za-z0-9_]+\.lean", source.get("path", "")) or
                not re.fullmatch(r"[A-Za-z0-9_.]+", source.get("declaration", "")) or
                type(source.get("line")) is not int or source["line"] < 1 or
                type(source.get("run")) is not int or source["run"] < 1):
                raise ValueError("Invalid historical source " + item["id"])
        aliases = [item["id"], item["name"], *item["aliases"]]
        if query is None or any(re.search(r"\b" + re.escape(words(a)) + r"\b", words(query)) for a in aliases):
            found.append(item)
    return found


def historical_report(items):
    out = []
    for item in items:
        out += ["", "### " + item["name"] + " (" + item["id"] + ")", "",
                "**" + item["status"] + ".**", item["scope"], "", "Scope limit: " + item["limit"]]
        for source in item["sources"]:
            archival_root = "https://github.com/gpartin/" + source.get("project", item["project"])
            url = archival_root + "/blob/" + source["rev"] + "/" + source["path"] + "#L" + str(source["line"])
            run = archival_root + "/actions/runs/" + str(source["run"])
            out.append(f"- [`{source['declaration']}`]({url}) | [historical exact proof run]({run})")
        if item.get("current_sources"):
            out += ["", "**Verified current owner evidence (not LeanPool acceptance).**", item["current_scope"]]
            for source in item["current_sources"]:
                current_root = "https://github.com/gpartin/" + source.get("project", item["project"])
                url = current_root + "/blob/" + source["rev"] + "/" + source["path"] + "#L" + str(source["line"])
                run = current_root + "/actions/runs/" + str(source["run"])
                out.append(f"- [`{source['declaration']}`]({url}) | [current exact owner proof run]({run})")
        out += ["", "Required next step: " + item["next"]]
    return out

def validate_needs(items, registered):
    seen = set()
    for item in items:
        if not isinstance(item, dict) or not all(isinstance(item.get(k), str) and item[k].strip()
                for k in ("id", "project", "question", "gap", "source")):
            raise ValueError(f"Incomplete research need: {item}")
        if not re.fullmatch(r"[A-Za-z0-9-]+", item["id"]) or item["id"] in seen:
            raise ValueError("Invalid or duplicate problem ID " + item["id"])
        seen.add(item["id"])
        if item.get("kind", "open") not in ("open", "extension"):
            raise ValueError("Invalid question kind " + item["id"])
        if item["project"] not in registered or item["source"] not in registered[item["project"]]:
            raise ValueError("Missing source for " + item["id"])
        if not isinstance(item.get("topics"), list) or not item["topics"] or set(item["topics"]) - PATTERNS.keys():
            raise ValueError("Invalid topics for " + item["id"])
        if not isinstance(item.get("known", []), list) or not all(isinstance(s, str) for s in item.get("known", [])):
            raise ValueError("Invalid existing results for " + item["id"])


def label(text):
    return hashlib.sha256(text.encode()).hexdigest()


def link(project, sha, file, dirty=False):
    if dirty or project in EXTRAS:
        return (checkout(project) / file).as_uri()
    return "https://github.com/gpartin/" + project + "/blob/" + sha + "/" + quote(file)


def action(name, file):
    if file.startswith("Bridge/") and name == "LeanRedShiftDerivation":
        if file.endswith("405.lean"):
            return "v40.5 axial material carrier and pulse on the infinite lattice"
        return "Historical radial clock compared with the v40.5 vacuum"
    if file.startswith("Bridge/") and name == "LeanKleinGordonDerivation":
        return "v40.5 periodic potential and incident variation"
    if file.startswith("Packets/"):
        return "Free spectral and packet results · check branch and scaling assumptions"
    if name in EXTRAS:
        return "Local research copy of " + EXTRAS[name]["owner"] + " · check branch"
    if name == "LeanDiracDerivation":
        if file.startswith("FieldBridge"):
            return "v40.5 · FieldBridge comparison"
        return "Dirac reference · check the action bridge"
    if PROJECTS[name]["lane"] == "submission":
        return "Submission copy · check its source assumptions"
    return BOOK["families"][name]


def brief(row):
    if row["summary"]:
        return row["summary"]
    phrase = words(row["name"].split(".")[-1])
    if row["kind"] not in PROOFS:
        return row["kind"].capitalize() + " of " + phrase
    # A mechanical gloss must never become an unreviewed scientific assertion.
    signature = row["signature"]
    # Only describe the outer form. Do not paraphrase nested conclusions as facts.
    depth = 0
    for i, ch in enumerate(signature):
        if ch in "([{⟨⦃":
            depth += 1
        elif ch in ")]}⟩⦄":
            depth -= 1
        elif not depth and ch == ":":
            conclusion = signature[i+1:].strip()
            break
    else:
        conclusion = ""
    if conclusion.startswith("∃"):
        form = "Proves existence under the stated assumptions"
    elif conclusion.startswith("∀ᶠ"):
        form = "Establishes an eventual or neighborhood condition"
    elif conclusion.startswith("∀"):
        form = "Gives a rule for every input satisfying the stated conditions"
    elif conclusion.startswith(("¬", "Not ")):
        form = "Rules out a condition under the stated assumptions"
    elif "↔" in conclusion:
        form = "Includes a two-way implication"
    elif "→" in conclusion:
        form = "Includes a conditional implication"
    elif any(mark in conclusion for mark in ("≤", "≥", " < ", " > ")):
        form = "Includes a quantitative comparison"
    elif " = " in conclusion:
        form = "Includes an equality"
    else:
        form = "States a result"
    return form + " concerning " + phrase + " in " + words(row["module"].split(".")[-1]) + "."


def annotate(row, obj):
    fact = BOOK["facts"].get(row["name"])
    row["boundary"] = ""
    if fact:
        row["summary"], row["boundary"] = fact[:2]
    row["description"] = "curated" if fact else ("source" if row["summary"] else "generated guide")
    row["summary"] = brief(row)
    row["status"] = "source"
    row["type"] = ""
    row["axioms"] = []
    row["refs"] = []
    if obj:
        row["type"], row["axioms"], row["refs"] = obj
        row["status"] = "object" if set(row["axioms"]) <= SAFE else "check axioms"
    if row["placeholder"] or row["kind"] == "axiom":
        row["status"] = "placeholder" if row["placeholder"] else "axiom"
    base = row["name"].split(".")[-1] + (" " + row["summary"] if row["description"] != "generated guide" else "")
    row["negative"] = bool((fact and len(fact) > 2 and fact[2] == "counterexample")
                           or BOUND.search(words(base)))
    row["topics"] = topics(base + " " + row["signature"] + " " + row["context"])
    row["hints"] = topics(row["module"].split(".")[-1] + " " + row["name"])
    row["key"] = row["project"] + "/" + row["file"] + "#" + row["name"]
    row["fingerprint"] = label(row["context"] + "\n" + row["signature"] + "\n" + row["tokens"])
    row["uses"] = []
    row["usedBy"] = []


def connect(rows, modules):
    full, short, by_module = defaultdict(list), defaultdict(list), defaultdict(list)
    for mod in modules:
        by_module[mod["module"]].append(mod)
    for i, row in enumerate(rows):
        row["id"] = i
        full[row["name"]].append(i)
        short[row["name"].split(".")[-1]].append(i)
    imports = {}
    for mod in modules:
        hits = set()
        for imp in mod["imports"]:
            options = by_module.get(imp, [])
            if mod["project"] not in EXTRAS:
                options = [x for x in options if x["project"] not in EXTRAS]
            same = [x for x in options if x["project"] == mod["project"]]
            if len(same or options) == 1:
                hit = (same or options)[0]
                hits.add((hit["project"], hit["module"]))
        imports[(mod["project"], mod["module"])] = hits
        mod["providers"] = sorted({n for n, _ in hits if n != mod["project"]})
    for i, row in enumerate(rows):
        scope = (row["project"], row["module"])
        token_text = row.pop("tokens")
        refs = row.pop("refs")
        compiled = bool(row["type"])
        for ref in sorted(set(refs if compiled else re.findall(NAME, token_text))):
            candidates = full.get(ref, []) if compiled or "." in ref else short.get(ref, [])
            if row["project"] not in EXTRAS:
                candidates = [k for k in candidates if rows[k]["project"] not in EXTRAS]
            elif any(rows[k]["project"] == row["project"] for k in candidates):
                candidates = [k for k in candidates if rows[k]["project"] == row["project"]]
            if not compiled:
                candidates = [k for k in candidates if
                              (rows[k]["project"], rows[k]["module"]) in imports[scope] | {scope}]
            if len(candidates) != 1 or candidates[0] == i:
                continue
            k = candidates[0]
            row["uses"].append(k)
            rows[k]["usedBy"].append(i)
    return full


def owner(name):
    return EXTRAS.get(name, {}).get("owner", name)


def duplicates(rows):
    clusters = defaultdict(list)
    for r in rows:
        if r["kind"] not in PROOFS:
            continue
        # Candidate signatures only. Names, notations and implicit context still need review.
        body = re.sub(r"^(?:theorem|lemma)\s+" + NAME, "", r["signature"])
        norm = " ".join((r["context"] + " " + body).split())
        if len(norm) > 16:
            clusters[norm].append(r["id"])
    return [ids for ids in clusters.values() if len({owner(rows[i]["project"]) for i in ids}) > 1]


def rank(rows, query, tags=(), target="", limit=12, external=False, proofs=False, only_changed=False, *, gap="", idf=None):
    request = relevance.intent(query, gap, target)
    terms = request[0] | request[1] | request[2]
    need = set(tags or topics(query))
    q = query.casefold().strip()
    scores = []
    for r in rows:
        if only_changed and not r["change"]:
            continue
        if external and owner(r["project"]) == owner(target):
            continue
        if proofs and (r["kind"] not in PROOFS or r["status"] in ("placeholder", "check axioms") or r["private"]):
            continue
        title = r["name"].casefold()
        exact = q and (title == q or title.split(".")[-1] == q)
        overlap = need.intersection(r["topics"])
        hints = need.intersection(r["hints"]) - overlap
        fields = r.get("_fields") or relevance.features_for(r)
        lexical = any(not terms.isdisjoint(f) for f in fields)
        if not (exact or lexical or overlap or hints or (q and q in title)):
            continue
        math_score, reasons = relevance.relevance(fields, request, idf or {}) if lexical else (0, [])
        if external and not (exact or overlap or math_score >= 7):
            continue
        score = (1000 if exact else 45 if q and q in title else 0)
        score += round(math_score) + len(overlap)*9 + len(hints)*2
        score += 3 * (r["description"] == "curated") + 2 * (r["kind"] in PROOFS)
        score -= 8 * (PROJECTS.get(r["project"], {}).get("lane") == "submission")
        if r["project"] in EXTRAS:
            score -= 1
        scores.append((-score, r["id"], sorted(overlap | hints) + reasons))
    results, counts, seen = [], defaultdict(int), set()
    for neg, i, why in sorted(scores):
        n = owner(rows[i]["project"])
        identity = (n, rows[i]["name"], rows[i]["fingerprint"])
        if external and identity in seen:
            continue
        seen.add(identity)
        if external and not only_changed and counts[n] >= 3:
            continue
        results.append({"id": i, "reason": why, "score": -neg})
        counts[n] += 1
        if len(results) == limit:
            break
    return results


def reviewed_results(mode, rows, needs):
    """Keep human-reviewed leads and owner applications out of blind ranking."""
    by_key = {r["key"]:r for r in rows if r["kind"] in PROOFS and not r["private"]
              and r["status"] in ("source","object")}
    folder = LOCAL / "question-review"
    supplements = {}
    local_apps = LOCAL / "extra-applications.json"
    if mode == "local" and local_apps.is_file():
        supplements = json.loads(local_apps.read_text(encoding="utf8"))
    review, evidence = {}, {}
    if mode == "local" and (folder / "review-keyed.json").is_file() and (folder / "evidence.json").is_file():
        review, evidence = [json.loads((folder / f).read_text(encoding="utf8"))
                            for f in ("review-keyed.json", "evidence.json")]
    for need in needs:
        need["reviewed"] = []
        if need["id"] in review:
            for key in review[need["id"]][1]:
                r = by_key.get(key)
                if r and r["fingerprint"] == evidence.get(key,{}).get("fingerprint") and (
                        owner(r["project"]) != owner(need["project"])):
                    need["reviewed"].append(r["id"])
        # A newer owner result can extend a published one. Keep both in
        # discovery, even when they answer the same registered question.
        for app in (APPLICATIONS.get(need["id"]), supplements.get(need["id"])):
            if not app:
                continue
            hits = [r for r in by_key.values() if r["name"] == app[0] and r["project"] == need["project"]]
            if len(hits) == 1:
                result = dict(id=hits[0]["id"], scope=app[1], limit=app[2])
                if "application" not in need:
                    need["application"] = result
                elif result["id"] != need["application"]["id"]:
                    need["local_followup"] = result
                need["prior"] = list(dict.fromkeys([hits[0]["id"], *need["prior"]]))


def build(mode="local", previous=None, *, pushed=None, before_only=False):
    """Fresh source index; only the local single-goal preflight skips catalog rankings.

    The reduced index is intentionally not publishable as a full dashboard or
    changes snapshot. Every need, provider, manifest, dirty overlay and reviewed
    result is still validated and resolved, regardless of the requested goal.
    """
    if before_only and (mode != "local" or previous is not None or pushed is not None):
        raise ValueError("Single-goal preflight requires a fresh local source index")
    historical_results()  # validate immutable historical records separately from current proof rows
    rows, modules, projects, register = [], [], {}, {}
    needs = [dict(q) for q in BOOK["needs"]]
    private = LOCAL / "extra-needs.json"
    if mode == "local" and private.exists():
        needs.extend(json.loads(private.read_text(encoding="utf8")))
    handoffs = []
    registry = dict(PROJECTS)
    if mode == "local":
        registry.update({key: dict(commit="", lane="local") for key in EXTRAS})
    for name, spec in sorted(registry.items()):
        if pushed and mode != "public":
            raise ValueError("Push comparison requires the public view")
        sha, files, dirty = (snapshot(name, mode, pushed[1]) if pushed and name == pushed[0]
                             else snapshot(name, mode))
        # Downstream V3 pins a sibling outside Lake. Read its verifier as data.
        if name == "LeanDarkMatterDerivation" and "V3/verify.py" in files:
            match = re.search(r'\(lens,\s*"([a-f0-9]{40})"', files["V3/verify.py"])
            if not match:
                raise ValueError("Review the changed V3 lensing pin format")
            handoffs.append((name, "V3/verify.py", "LeanLensingDerivation", match[1]))
        for packet_manifest in MANIFESTS:
            if packet_manifest not in files:
                continue
            for dep in json.loads(files[packet_manifest])["packages"]:
                if dep["name"] in PROJECTS and dep["name"] != name:
                    if not re.fullmatch("[0-9a-f]{40}", dep.get("rev","")):
                        raise ValueError("Invalid downstream pin in " + name)
                    handoffs.append((name, packet_manifest, dep["name"], dep["rev"]))
        if name in EXTRAS:
            # Local research siblings are searchable but never public providers.
            files = {p: t for p, t in files.items() if p != "research-needs.json"}
        register[name] = set(files)
        extra = json.loads(files.get("research-needs.json", "[]"))
        for item in extra:
            if item.get("project") != name:
                raise ValueError("Wrong owner of " + item["id"])
            needs.append(item)
        # Experimental software is indexed as source data, never promoted by local compiled overlays.
        owner = EXTRAS.get(name, {}).get("owner", name)
        experimental = PROJECTS.get(owner, {}).get("lane") == "experimental"
        evidence = compiler.overlay(name, files) if mode == "local" and not experimental else {}
        deps = json.loads(files.get("lake-manifest.json", "{}")).get("packages", [])
        project = dict(sha=sha, pin=spec["commit"], lane=spec["lane"], scope=action(name, ""),
                       dirty=sorted(dirty), files=0, count=0, evidence=0, imports=[],
                       lean=files.get("lean-toolchain", "").strip(),
                       dependencies={d["name"]: d.get("rev", "path") for d in deps if d["name"] in PROJECTS})
        projects[name] = project
        for file, text in sorted(files.items()):
            if not file.endswith(".lean"):
                continue
            mod = file[:-5].replace("/", ".")
            folder, _, member = mod.partition(".")
            if folder in DOWNSTREAM and member and member != "Audit":
                mod = member
            if file.startswith("V3/") and name == "LeanDarkMatterDerivation":
                mod = mod[3:]
            imports, decls = parse(text)
            modules.append(dict(project=name, module=mod, file=file, imports=imports))
            project["files"] += 1
            for row in decls:
                row.update(project=name, module=mod, file=file, action=action(name, file),
                           url=link(name, sha, file, mode == "local") + "#L" + str(row["line"]),
                           dirty=file in dirty)
                annotate(row, evidence.get((file, row["name"])))
                project["count"] += row["kind"] in PROOFS
                project["evidence"] += bool(row["type"])
                rows.append(row)
    validate_needs(needs, register)
    names = connect(rows, modules)
    for proj in projects.values():
        proj["handoffs"] = []
    for project, path, name, sha in handoffs:
        projects[project]["handoffs"].append(dict(file=path, project=name, required=sha,
                                            found=projects[name]["sha"], match=projects[name]["sha"] == sha))
    for n, proj in projects.items():
        proj["imports"] = sorted({q for m in modules if m["project"] == n for q in m["providers"]})
    old = {r["key"]: r["fingerprint"] for r in (previous or {}).get("rows", [])}
    for r in rows:
        if pushed and r["project"] != pushed[0]:
            r["change"] = ""
            continue
        r["change"] = ("new" if r["key"] not in old else "changed" if old[r["key"]] != r["fingerprint"]
                       else "") if previous is not None else ""
        old.pop(r["key"], None)
    idf = None if before_only else relevance.weights(rows)
    for need in needs:
        n = need["project"]
        need["url"] = link(n, projects[n]["sha"], need["source"], mode == "local")
        need["prior"] = [i for k in need.get("known", []) for i in names.get(k, []) if rows[i]["project"] == n]
        if len(need["prior"]) != len(need.get("known", [])):
            raise ValueError("Missing or ambiguous prior result for " + need["id"])
        if not before_only:
            need["matches"] = rank(rows, need["question"], need["topics"], n, 9, True, True, gap=need["gap"], idf=idf)
            need["alerts"] = [h for h in rank(rows, need["question"], need["topics"], n,
                                        len(rows), True, True, only_changed=True, gap=need["gap"], idf=idf) if h["score"] >= 20]
    reviewed_results(mode, rows, needs)
    for r in rows:
        r.pop("_fields", None)
    return dict(mode=mode, projects=projects, rows=rows, modules=modules, needs=needs,
                aliases=BOOK["aliases"], duplicates=duplicates(rows), removed=sorted(old))


def publish(path, blob):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
        out.write(blob)
    os.replace(out.name, path)


def encode(data):
    return gzip.compress(json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode(),
                         compresslevel=5, mtime=0)


def load(mode):
    path = LOCAL / (mode + ".json.gz")
    return json.loads(gzip.decompress(path.read_bytes())) if path.exists() else None


def generate(mode):
    data = build(mode, load(mode))
    publish(LOCAL / (mode + ".json.gz"), encode(data))
    return data
