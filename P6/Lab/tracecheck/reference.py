"""Independent event partition. No calls to the production clipper."""
from fractions import Fraction as Q


def partition(t, x, lo, hi, kind):
    for i in range(len(t)-1):
        a,b = t[i:i+2]
        u,v = x[i:i+2]
        hits = [lo <= z <= hi for z in (u,v)]
        if kind in ("hold","span"):
            if hits[0] and (kind == "hold" or hits[1]):
                yield i,a,b
        elif kind == "linear":
            points={a,b}
            if v!=u:
                for z in (lo,hi):
                    root=(a*(v-z)+b*(z-u))/(v-u)
                    if a<root<b:
                        points.add(root)
            ordered=sorted(points)
            for p,q in zip(ordered,ordered[1:]):
                mid=(p+q)/2
                y=((b-mid)*u+(mid-a)*v)/(b-a)
                if lo <= y <= hi:
                    yield i,p,q
        else:
            raise ValueError(kind)


def crosscheck(trace,kind,total,witnesses):
    parts=list(partition(trace.time,trace.signal,trace.low,trace.high,kind))
    return parts==witnesses and sum((b-a for _,a,b in parts),Q(0))==total
