"""Partial identification of exponential decay and a missing trajectory value."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as Q
def cones(observations,speed,at):
    speed,at=Q(str(speed)),Q(str(at))
    if speed<0:raise ValueError('speed')
    pts=[tuple(Q(str(v)) for v in obs) for obs in observations]
    if not pts or any(e<0 for t,x,e in pts):raise ValueError('observations')
    def envelope(s):
        return max(y-e-speed*abs(s-t) for t,y,e in pts),min(y+e+speed*abs(s-t) for t,y,e in pts)
    nodes=sorted({t for t,_,_ in pts}|{at})
    spans=[envelope(t) for t in nodes]
    if any(l>h for l,h in spans):return {'status':'inconsistent'}
    return dict(status='feasible',limits=list(map(str,envelope(at))),
                paths=[[[str(t),str(v[i])] for t,v in zip(nodes,spans)] for i in [0,1]])

def decay(x0,k,observations,at):
    with localcontext() as ctx:
        ctx.prec=60
        x,t=D(str(x0)),D(str(at))
        lo,hi=map(lambda z:D(str(z)),k)
        if not (x>0 and t>=0 and 0<=lo<=hi):raise ValueError('domain')
        inconsistent={'status':'inconsistent'}
        pts=[(0,str(x),0)]
        for row in observations:
            s,y,e=[D(str(v)) for v in row]
            if s<0 or e<0:raise ValueError('domain')
            if y+e<=0:return inconsistent
            if s==0:
                if abs(x-y)>e:return inconsistent
                continue
            pts.append(row)
            lo=max(lo,((x/(y+e)).next_minus().ln().next_minus()/s).next_minus())
            if y>e:hi=min(hi,((x/(y-e)).next_plus().ln().next_plus()/s).next_plus())
        if hi<lo:return inconsistent
        if t==0:l=h=x
        else:
            l=(x*(-hi*t).next_minus().exp().next_minus()).next_minus()
            h=(x*(-lo*t).next_plus().exp().next_plus()).next_plus()
        return dict(status='feasible',rates=list(map(str,[lo,hi])),limits=list(map(str,[l,h])),
                    witnesses=[str(hi),str(lo)],cones=cones(pts,str((hi*x).next_plus()),str(t)))
