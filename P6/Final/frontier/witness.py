"""Sharp residence certificates for closed bands, including interior targets."""
from fractions import Fraction as Q
from tracecheck.bounds import bounds,_extreme
from tracecheck.exact import Trace,parse_number,verify,interval
from . import identify

def gap(x,y,T,a,b,V,d):
    L,p=_extreme(x,y,T,a,b,V,False)
    U,q=_extreme(x,y,T,a,b,V,True)
    if not L<=d<=U:raise ValueError('infeasible target')
    if d==L:return p
    if d==U:return q
    if a<=x<=b and a<=y<=b:
        edge,sign=(a,-1) if x+y<=a+b else (b,1)
        reach=abs(x-edge)/V
        outside=T-d
        pts=[(0,x),(reach,edge),(reach+outside/2,edge+sign*outside*V/2),
             (reach+outside,edge),(T-abs(y-edge)/V,edge),(T,y)]
    elif a<=x<=b:
        return [(T-s,z) for s,z in reversed(gap(y,x,T,a,b,V,d))]
    else:
        u,v=[min(b,max(a,z)) for z in (x,y)]
        enter=T-abs(y-v)/V-d
        pts=[(0,x),(enter-abs(x-u)/V,x),(enter,u),(enter+d,v),(T,y)]
    return list(dict.fromkeys(pts))

def audit(t,V,path):
    if path[0][0]!=t.time[0] or path[-1][0]!=t.time[-1]:raise ValueError('domain')
    if any(dict(path).get(a)!=x for a,x in zip(t.time,t.signal)):raise ValueError('sample')
    closed=boundary=Q(0)
    for (a,x),(b,y) in zip(path,path[1:]):
        if b<=a or abs(y-x)>V*(b-a):raise ValueError('slope or order')
        p=interval(a,b,x,y,t.low,t.high,'linear')
        if p:closed+=p[1]-p[0]
        if x==y and x in [t.low,t.high]:boundary+=b-a
    return closed,closed-boundary

def construct(t,V,target):
    lo,hi=bounds(t,V)
    if not lo[0]<=target<=hi[0]:raise ValueError('target')
    left=target-lo[0];path=[(t.time[0],t.signal[0])]
    for i,(a,b) in enumerate(zip(t.time,t.time[1:])):
        args=t.signal[i],t.signal[i+1],b-a,t.low,t.high,V
        l=_extreme(*args,False)[0];u=_extreme(*args,True)[0]
        extra=min(left,u-l);left-=extra
        path.extend((a+s,x) for s,x in gap(*args,l+extra)[1:])
    closed,opened=audit(t,V,path)
    if closed!=target:raise ArithmeticError('witness mismatch')
    return dict(duration=str(closed),open_diagnostic=str(opened),path=[[str(a),str(x)] for a,x in path])

def challenge(c,rate):
    if parse_number(c.get('amplitude_error',0)):raise ValueError('requires exact readings')
    if c['method']=='unsupported':raise ValueError('outside scope')
    t=Trace.read(c['trace']);V=parse_number(rate)
    if V<0:raise ValueError('rate')
    r=verify(c);d=Q(r['value']);tol=Q(r['tolerance'])
    (l,_),(u,_)=bounds(t,V)
    witnesses={}
    if l<=d+tol and u>=d-tol:witnesses['support']=construct(t,V,min(u,max(l,d)))
    if l<d-tol or u>d+tol:witnesses['refute']=construct(t,V,max([l,u],key=lambda z:abs(z-d)))
    return dict(limits=[str(l),str(u)],witnesses=witnesses,rate=str(V),scope='continuous exact observations, closed band')
