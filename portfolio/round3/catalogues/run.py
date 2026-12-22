"""LIMEN. Evaluate all subcatalogues, holding the physical instance fixed."""
import csv
import sys
import time
from itertools import combinations
from pathlib import Path
from collections import Counter

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1] / "round2/coverage"
sys.path.insert(0, str(BASE))
from four import WINDOWS, risks

CATS = [c for n in range(2,8) for c in combinations(WINDOWS,n)]
SETS = {c:frozenset(c) for c in CATS}
PAIRS = {c:list(combinations(c,2)) for c in CATS}
NEXT = {c:[d for d in CATS if len(d)==len(c)+1 and SETS[c]<SETS[d]] for c in CATS}


def optimizers(cost):
    fixed = {(x,y):max(row[y] for row in cost[x].values()) for x,y in CATS[:21]}
    scores = {}
    for c in CATS:
        f = min(fixed[p] for p in PAIRS[c])
        # Exact max-min for each first window.
        a = min(max(min(row[y] for y in c if y!=x) for row in cost[x].values()) for x in c)
        assert a<=f
        scores[c]=(f,a)
        if a<f:
            # At the best adaptive cost, success needs a suitable continuation
            # in every row, but no pair of windows can cover all rows.
            for k in (a-1,a):
                feasible = False
                for x in c:
                    valid = [{y for y in c if y!=x and r[y]<=k} for r in cost[x].values()]
                    assert not set.intersection(*valid)
                    feasible |= all(valid)
                assert feasible==(k==a)
    return scores


def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    start = time.process_time()
    counts = Counter()
    wins = []
    with (BASE/"triples.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows)==5184 and len(CATS)==120
    with (HERE/"scores.csv").open("w",newline="") as f:
        out=csv.writer(f,lineterminator="\n")
        out.writerow(["times","nodes","phase"]+["+".join(c) for c in CATS])
        for r in rows:
            nodes=list(map(int,r['nodes']))
            lo=[x+y-6 for x,y in zip(nodes,nodes[1:])]
            hi=[2*int(t) for t in r['times']]
            cost=risks(lo,hi,int(2*float(r['phase'])))
            scores=optimizers(cost)
            previous=[]
            key=[r["times"],r["nodes"],r["phase"]]
            out.writerow(key+[f"{f}:{a}" for f,a in scores.values()])
            for c,(fixed,adaptive) in scores.items():
                if fixed==adaptive:
                    continue
                if len(c)==3:
                    previous.append(f"{'+'.join(c)}:{fixed}:{adaptive}")
                minimal = not any(SETS[d]<SETS[c] and u>v for d,(u,v) in scores.items())
                lost=[]
                retained=[]
                for d in NEXT[c]:
                    u,v=scores[d]
                    assert u<=fixed and v<=adaptive
                    added=next(iter(SETS[d]-SETS[c]))
                    (lost if u==v else retained).append(added)
                wins.append(key+["+".join(c),fixed,adaptive,int(minimal)," ".join(lost)," ".join(retained)])
                counts[len(c),int(minimal),fixed-adaptive]+=1
            assert " ".join(previous)==r['catalog_fixed_adaptive']
    with (HERE/"gains.csv").open("w",newline="") as f:
        out=csv.writer(f,lineterminator="\n")
        out.writerow(["times","nodes","phase","catalog","fixed","adaptive","minimal","lost_on_add","kept_on_add"])
        out.writerows(wins)
    print("size, minimal, gain",counts,"CPU",time.process_time()-start)


if __name__=="__main__":
    main()
