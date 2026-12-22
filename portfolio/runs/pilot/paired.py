"""Family-paired exploratory estimates. No inference needed."""
import json
from itertools import product
from pilot import HERE, jobs, digest


def read(name):
    return [json.loads(l) for l in (HERE/name).read_text().splitlines()]


def letter(row):
    a, b = row["scores"]
    assert a != b
    return "A" if a > b else "B"


def analyze():
    rows = read("scores.jsonl")
    cpu = read("cpu_partial.jsonl")
    assert len(rows) == 144 and len(cpu) == 13
    for a, b in zip(cpu, rows):
        assert a["uid"] == b["uid"] and a["prompt_sha256"] == b["prompt_sha256"]
    print("Partial CPU", len(cpu), sum(r["tokens"] for r in cpu),
          round(sum(r["seconds"] for r in cpu), 3),
          "changed letters", sum(letter(a)!=letter(b) for a,b in zip(cpu, rows)))
    answers = {}
    counts = {}
    for (uid, text, truth, bucket), r in zip(jobs(), rows, strict=True):
        assert uid == r["uid"] and digest(text) == r["prompt_sha256"]
        family, sister, shift, claim, order, mode = uid.split("-")
        answer = letter(r) == ("A" if order == "0" else "B")
        answers[mode, shift, family, sister, truth, order] = answer
        counts[mode, shift, order, truth] = counts.get((mode,shift,order,truth), 0)+answer
    assert len(answers) == 144
    print("True verdicts by mode, shift, order, gold", sorted(counts.items()))
    for mode, shift in [("trace","0"),("trace","5"),("given","0")]:
        flips = sum(value != answers[m,s,f,j,t,"1"] for (m,s,f,j,t,o),value in answers.items()
                    if (m,s,o) == (mode,shift,"0"))
        print(mode, shift, "menu flips", flips)
    for order in ["0","1"]:
        def correct(f,j,s):
            return int(all(answers["trace",s,f,j,t,order] == t for t in (True,False)))
        families = [f"D{i:02}" for i in range(1,9)]
        pairs = [[sum(correct(f,j,s) for j in "01") for f in families] for s in ["0","5"]]
        delta = [y-x for x,y in zip(*pairs)]
        loo = [100*(sum(delta)-x)/14 for x in delta]
        print("order",order,"pair counts",pairs,"difference pp",100*sum(delta)/16,"LOO",min(loo),max(loo))
        print("verdict changes after shift", sum(
            answers["trace","0",f,j,t,order] != answers["trace","5",f,j,t,order]
            for f,j,t in product(families,"01",(True,False))))


if __name__ == "__main__":
    analyze()
