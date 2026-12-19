"""Evaluate held snapshots. No reviewed answer is passed into the ranker."""
import argparse
import gzip
import json
from pathlib import Path

from research import index, relevance


def benchmark(folder):
    def read(name):
        return json.loads((folder/name).read_text(encoding="utf8"))
    def data(name):
        return json.loads(gzip.decompress((folder/name).read_bytes()))
    local, public = data("local.json.gz"), data("public.json.gz")
    old = {q['id']:q for q in read('ranking.json')}
    questions = {q['id']:q for q in local['needs']}
    assert questions.keys() == old.keys()
    now = {i:{} for i in questions}
    for view, n in [(local,9),(public,12)]:
        rows = view["rows"]
        weights = relevance.weights(rows)
        for i, q in questions.items():
            hits = index.rank(rows,q["question"],q["topics"],q["project"],n,True,True,
                              gap=q["gap"],idf=weights)
            now[i][view["mode"]] = [rows[h["id"]]["key"] for h in hits]
    answers = read("review-keyed.json")
    def matched(r):
        return {i:sorted(set(answers[i][1]).intersection(r[i]["local"]+r[i]["public"])) for i in r}
    a,b = matched(old),matched(now)
    lost = [i for i in a if a[i] and not b[i]]
    print(len(a), "questions. Old and new overlap:", sum(map(bool,a.values())), sum(map(bool,b.values())))
    print("Lost:",lost)
    for i in ("SCH-DIRAC","SCH-PACKET","SCH-ERROR","MAX-PACKETS"):
        print(i,[k.split("#")[-1] for k in b[i]])
    (folder/"ranking-replay.json").write_text(json.dumps(dict(old=a,new=b,hits=now),indent=1),encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    benchmark(parser.parse_args().folder)
