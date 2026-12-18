"""Conservative source discovery. Compiled Lean types take precedence over headers."""
import re
from bisect import bisect_right

IDENT = r"(?:«[^»]+»|[^\W\d][\w'₀-₉!?ₐ-ₜ]*)"
NAME = IDENT + r"(?:\." + IDENT + r")*"
COMMAND = re.compile(
    r"(?m)^[ \t]*(?:@\[[^\]]*\]\s*)*"
    r"(?:(?:private|protected|noncomputable|public|unsafe|partial|meta|local|scoped|nonrec)\s+)*"
    r"(?P<kind>theorem|lemma|axiom|opaque|def|abbrev|structure|class|inductive|example|instance|"
    r"namespace|section|end|variable|variables|import|open|include|omit|set_option|attribute|"
    r"syntax|macro|elab|notation|run_cmd|initialize|export|alias|deriving|#check|#print)\b"
    r"(?:[ \t]+(?P<name>" + NAME + r"))?")
KINDS = {"theorem", "lemma", "def", "abbrev", "opaque", "axiom", "structure", "class", "inductive"}


def masked(text):
    # Strip nested comments, line comments, raw and ordinary strings without moving offsets.
    out = list(text)
    docs = {}
    i = 0
    markers = re.compile(r'/-|--|(?<!\w)r#*"|"')
    while m := markers.search(text, i):
        start = m.start()
        i = m.end()
        token = m.group()
        if token == "--":
            i = text.find("\n", i)
            if i < 0:
                i = len(text)
        elif token == "/-":
            depth = 1
            while depth and i < len(text):
                if text.startswith("/-", i):
                    depth += 1
                    i += 2
                elif text.startswith("-/", i):
                    depth -= 1
                    i += 2
                else:
                    i += 1
            if text.startswith("/--", start):
                docs[i] = text[start + 3:i - 2].strip()
        elif token.startswith("r"):
            close = '"' + token[1:-1]
            end = text.find(close, i)
            i = len(text) if end < 0 else end + len(close)
        else:
            while i < len(text):
                i += 1
                if text[i - 1] == '"':
                    break
                if text[i - 1] == "\\":
                    i = min(i + 1, len(text))
        for j in range(start, i):
            if text[j] != "\n":
                out[j] = " "
    return "".join(out), docs


def delim(mask):
    stack = []
    for i, ch in enumerate(mask):
        if ch in "([{⟨⦃":
            stack.append(ch)
        elif ch in ")]}⟩⦄" and stack:
            stack.pop()
        elif not stack and (mask.startswith(":=", i) or mask.startswith(" where", i)):
            return i
    return len(mask)


def parse(text):
    mask, docs = masked(text)
    offsets = sorted(docs)
    lines = [m.start() for m in re.finditer("\n", mask)]
    tokens = list(COMMAND.finditer(mask))
    imports, rows, stack = [], [], []
    for i, token in enumerate(tokens):
        kind, name = token["kind"], token["name"]
        first = token.start()
        end = tokens[i + 1].start() if i + 1 < len(tokens) else len(text)
        if kind == "import":
            imports.extend(re.findall(NAME, mask[token.end("kind"):end].split("\n")[0]))
        if kind in ("namespace", "section"):
            stack.append((name if kind == "namespace" else "", []))
        elif kind == "end" and stack:
            stack.pop()
        elif kind in ("variable", "variables"):
            if not stack:
                stack.append(("", []))
            stack[-1][1].append(" ".join(mask[first:end].split()))
        if kind not in KINDS or not name:
            continue
        prefix = ".".join(x for x, _ in stack if x)
        full = name.removeprefix("_root_.") if name.startswith("_root_.") else (
            prefix + "." + name if prefix else name)
        stop = token.end("name") + delim(mask[token.end("name"):end])
        signature = text[token.start("kind"):stop].strip()
        j = bisect_right(offsets, first) - 1
        doc = docs[offsets[j]] if j >= 0 and not mask[offsets[j]:first].strip() else ""
        rows.append(dict(name=full, kind=kind, line=bisect_right(lines, token.start("kind")) + 1,
                         signature=signature, context="\n".join(v for _, vs in stack for v in vs),
                         summary=" ".join(doc.split()), private="private" in mask[first:token.start("kind")],
                         placeholder=bool(re.search(r"\b(sorry|admit|sorryAx)\b", mask[first:end])),
                         tokens=mask[first:end]))
    return sorted(set(imports)), rows
