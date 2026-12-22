"""Perturb each threshold by -0.10, 0, +0.10 s using exact 1/20 s units."""
import csv
from itertools import product, combinations
from four import HERE, measurements, WINDOWS
from triples import evaluate


def leaves(times,nodes,catalogue):
    lo = [a+b-6 for a,b in zip(nodes,nodes[1:])]
    hi = [2*t for t in times]
    if len(times)==3:
        # A fourth gap of zero width, never queried, contributes exactly zero.
        lo.append(0)
        hi.append(0)
    for (a,b),table in measurements(lo,hi,1).items():
        x,y = WINDOWS[a],WINDOWS[b]
        if x in catalogue and y in catalogue:
            for (i,j),(l,u) in table.items():
                yield x,y,i,j,l*10,u*10


def main():
    domains = [
        ((1,4,2),(3,3,3,3),("C","AB","BC"),(10,30,60,90,120)),
        ((1,1,2,3),(3,3,3,3,4),("D","BC","CD"),(23,49,75,101,127))]
    with (HERE/"perturb.csv").open("w",newline="") as f:
        out=csv.writer(f,lineterminator="\n")
        out.writerow(["gaps","changes_in_tenths","fixed","adaptive","gain"])
        for ts,nodes,cat,base in domains:
            table=list(leaves(ts,nodes,cat))
            for changes in product((-1,0,1), repeat=5):
                targets=[v+2*h for v,h in zip(base,changes)]
                matrix = {w:{} for w in cat}
                for x,y,i,j,l,u in table:
                    m=sum(l<t<=u for t in targets)
                    for w,k,z in ((x,i,y),(y,j,x)):
                        r=matrix[w].setdefault(k,{})
                        r[z]=max(r.get(z,0),m)
                fixed,adaptive=evaluate(matrix,cat)
                a,b=min(fixed.values()),min(adaptive.values())
                assert a>=b
                if not any(changes):
                    assert (a,b)==(len(ts)-1,len(ts)-2)
                out.writerow([len(ts)," ".join(map(str,changes)),a,b,a-b])


if __name__=="__main__":
    main()
