"""Lexical and mathematical cues only. No proof equivalence or type inference."""
from collections import Counter
from functools import lru_cache
from math import log
import re

STOP = set("""what why there not be may can could how from of at in for when by will any an a the to
and which is are both it same with do if under this on that was as have through our without
these they their who via than does would one between given already no theorem lemma def variable
assumption using then use assumptions true real nat fun fin let forall prop type zero ne eq""".split())

# Ordinary synonyms, spelling variants and notation. Keep repository names, question
# IDs and answer keys out of the scoring model.
GROUPS = """
limit convergence converges converge tendsto convergent limiting
sum sums summing summation superposition superpositions
error errors defect defects deviation remainder residual discrepancy
bound bounds bounded estimate estimates budget control
angle deflection bend bending bent turn heading direction
detect sensor detector detectors receiver receivers detection
phase phaseangle
shift redshift redshifted
timing times time temporal duration
reference calibration calibrate calibrated
unit units scale scales
meter instrument instruments
clock clocks
matter massive material
light optical photon radiation photons
mass masses
identity equality equal
class classification classify
propagate propagation propagating travel travels traveling
frequency frequencies rate rates
wave waves wavefunction waveform wavefunctions
packet packets envelopes envelope
energy energies
spatial space position
current currents
charge charges charged
mode modes fourier
vary varies varying variable
conservation conserved balance
measurement measurements measured measure measuring
momentum momenta
solution solutions solves solve
motion moving move
chi
psi
directional directions
transport transported transmission
positive positivity
uniform uniformly
sign signs
density densities
source sources
linearization linearized tangent
persistence persist persistent sustained lasting
overlap interference
step steps update recurrence
path paths
action lagrangian
potential potentials
exchange transfer
obstruction counterexample mismatch impossible
acceleration accelerate
selection select selects selected
gradient gradients
force forces
region regional
""".strip().splitlines()
NORMAL = {w:g.split()[0] for g in GROUPS for w in g.split()}
SYMBOLS = str.maketrans({"χ":" chi ", "Ψ":" psi ", "ψ":" psi ", "∑":" sum ", "∀":" ",
                         "∃":" exists ", "≤":" bound ", "≥":" bound ", "²":" square ",
                         "↔":" iff ", "𝓝":" limit ", "∂":" deriv "})


def terms(s):
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", s.translate(SYMBOLS)).casefold()
    return frozenset(NORMAL.get(w,w) for w in re.findall(r"[^\W_]+", s)
                     if len(w)>1 and not w.isnumeric() and w not in STOP)


def split_type(signature):
    """Split at a top-level result colon, ignoring typed binders and :=."""
    depth = 0
    for i, ch in enumerate(signature):
        if ch in "([{⦃⟨":
            depth += 1
        elif ch in ")]}⦄⟩":
            depth = max(0, depth-1)
        elif not depth and ch == ":" and not signature.startswith(":=", i):
            return signature[:i], signature[i+1:]
    return "", signature


@lru_cache(maxsize=40000)
def features(name, module, signature, context, description):
    lhs, rhs = split_type(signature)
    title = terms(name.split(".")[-1])
    result = terms(rhs)
    given = terms(lhs.partition(" ")[2].partition(" ")[2]+" "+context)
    scope = terms(module.split(".")[-1]+" "+description)
    return title, result, given, scope


def features_for(r):
    return features(r["name"], r.get("module",""), r["signature"], r.get("context",""),
                    r["summary"] if r["description"] != "generated guide" else "")


def weights(rows):
    df = Counter()
    for row in rows:
        fields = features_for(row)
        row["_fields"] = fields
        df.update(frozenset.union(*fields))
    return {t:min(3.0, 0.6 + log((len(rows)+1)/(n+1))/2) for t,n in df.items()}


def intent(query, gap, target=''):
    """Infer general proof shapes from the goal, without matching its owner."""
    main, context = terms(query), terms(gap) | (terms(target) - {"lean", "derivation", "work", "invariance"})
    all_terms = main | context
    extra = set()
    if "superpos" in query.lower() or "wavefunction" in query.lower():
        extra.update(("sum", "packet", "finite", "wave"))
    if {"momentum", "band"} & all_terms and {"correction","error","phase"} & all_terms:
        extra.update(("phase","packet","error","bound","frequency"))
    if "shell" in all_terms:
        extra.update(("mass","energy","square","positive","momentum"))
    if "limit" in all_terms or "continuum" in all_terms:
        extra.update(("limit", "error"))
    if "inverse" in all_terms and "distance" in all_terms:
        extra.update(("tail", "kernel"))
    if "stability" in all_terms:
        extra.update(("bound","error"))
    if "packet" in main:
        extra.add("sum")
    if {"packet", "sum"} & (extra | all_terms):
        extra.update(("mode", "step", "history", "finite", "phase"))
    if "angle" in all_terms and {"optical", "outgoing", "deflection", "lens", "lensing"} & all_terms:
        extra.update(("detect", "limit", "flux"))
    return main, context-main, extra-all_terms


def relevance(fields, request, idf):
    title, result, given, scope = fields
    main, context, extra = request
    score, reasons = 0.0, []
    seen = set()
    for field, weight, label in ((title, 3, "name"), (result, 2.5, "result"),
                                 (given, 1.25, "input"), (scope, 1, "context")):
        for terms_, factor in ((main, 1), (context, .70), (extra, .78)):
            hits = field.intersection(terms_) - seen
            if hits:
                seen.update(hits)
                score += weight * factor * sum(idf.get(t,1) for t in sorted(hits))
                reasons.append(label+" "+", ".join(sorted(hits)))
    # Prefer focused lemmas to long certificates mentioning every subject.
    score *= min(1, (24 / max(1, len(result) + len(given))) ** .65)
    shapes = []
    if "shell" in (main | context) and {"energy", "mass", "square"} <= title | result | given and "positive" in title:
        shapes.append("positive mass shell")
    if "packet" in main | extra and {"packet", "phase", "error"} <= title:
        shapes.append("packet phase control")
    if "sum" in main | extra and "packet" in title and "sum" in result:
        if "step" in title:
            shapes.extend(["finite sum", "recurrence"])
        if "phase" in result and "bound" in title and ("frequency" in result or "dt" in result):
            shapes.extend(["finite sum", "frequency bound"])
    if "sum" in extra and "finite" in title and "wave" in title and "equation" in title:
        shapes.append("finite wave equation")
    if "angle" in main and "detect" in title and "limit" in title:
        shapes.append("detector limit")
    return score + 18 * len(shapes), reasons + shapes
