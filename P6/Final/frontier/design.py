"""Finite minimax sampling with exact inner optimization."""
from fractions import Fraction as Q
from itertools import combinations
from tracecheck.bounds import bounds
from tracecheck.exact import Trace,parse_number

def lines(t,x,T,V,z):
    a,b=t.low,t.high
    p,q=[min(b,max(a,u)) for u in (x,z)]
    return (Q(0),T*V-abs(x-p)-abs(z-q)),(T*V,p+q-2*a,2*b-p-q)

def width(t,x,T,V,z):
    upper,lower=lines(t,x,T,V,z)
    return (max(upper)-min(lower))/V

def slot(t,V,s):
    if V<=0:raise ValueError('positive speed required')
    if s in t.time or not t.time[0]<s<t.time[-1]:raise ValueError('slot outside a gap')
    (l,_),(u,_)=bounds(t,V)
    i=next(i for i,b in enumerate(t.time) if b>s)
    x,y=t.signal[i-1:i+1]
    A=s-t.time[i-1];B=t.time[i]-s
    rest=u-l-width(t,x,A+B,V,y)
    low=max(x-A*V,y-B*V);high=min(x+A*V,y+B*V)
    breaks=sorted({low,high}|{z for z in [t.low,t.high] if low<z<high})
    points=set(breaks)
    for a,b in zip(breaks,breaks[1:]):
        for h,T in [(x,A),(y,B)]:
            for p,q in zip(lines(t,h,T,V,a),lines(t,h,T,V,b)):
                for j,k in combinations(range(len(p)),2):
                    d=p[j]-p[k];e=q[j]-q[k]
                    if d*e<0:points.add(a+(b-a)*d/(d-e))
    vals={z:rest+width(t,x,A,V,z)+width(t,y,B,V,z) for z in sorted(points)}
    worst=max(vals,key=vals.get)
    # Exact trapezoids on the affine cells, conditional on a uniform feasible value.
    knots=sorted(vals)
    avg=vals[worst] if high==low else sum((b-a)*(vals[a]+vals[b])/2 for a,b in zip(knots,knots[1:]))/(high-low)
    return dict(expected_gain=str(u-l-avg),time=str(s),feasible=[str(low),str(high)],worst_signal=str(worst),
                width=str(vals[worst]),gain=str(u-l-vals[worst]),knots={str(z):str(v) for z,v in vals.items()})

def design(record,rate,slots=None):
    if parse_number(record.get('amplitude_error',0)):raise ValueError('exact samples required')
    t=Trace.read(record['trace']);V=parse_number(rate)
    (l,_),(u,_)=bounds(t,V)
    if not V:return dict(initial='0',best=[],options=[],reason='constant signal')
    times=([parse_number(x) for x in slots] if slots is not None else [(a+b)/2 for a,b in zip(t.time,t.time[1:])])
    if not times or len(times)>256:raise ValueError('supply 1–256 candidate slots')
    options=[slot(t,V,s) for s in sorted(set(times))]
    gain=max(Q(p['gain']) for p in options)
    expected=max(Q(p['expected_gain']) for p in options)
    return dict(initial=str(u-l),uniform_best=[p['time'] for p in options if Q(p['expected_gain'])==expected and expected>0],best=[p['time'] for p in options if Q(p['gain'])==gain and gain>0],
                options=options,reason='finite slots' if gain>0 else 'no guaranteed gain')

def integrating(record,rate,epsilon,budget=1):
    """Independent gap durations, additive width, equal cost, at most one reading per gap."""
    if parse_number(record.get('amplitude_error',0)):raise ValueError('exact samples required')
    t=Trace.read(record['trace']);V=parse_number(rate)
    n=len(t.time)-1
    if type(budget)!=int or not 0<=budget<=n:raise ValueError('invalid budget')
    e=epsilon if isinstance(epsilon,list) else [epsilon]*n
    if len(e)!=n:raise ValueError('one error per gap')
    gaps=[]
    for i,item in enumerate(e):
        err=parse_number(item)
        if err<0:raise ValueError('negative error')
        g=Trace(t.time[i:i+2],t.signal[i:i+2],t.low,t.high,t.unit)
        (l,_),(u,_)=bounds(g,V)
        w=u-l;res=min(w,2*err)
        gaps.append(dict(index=i,start=str(g.time[0]),end=str(g.time[1]),limits=[str(l),str(u)],
                         error=str(err),worst_reading=str((l+u)/2),residual=str(res),gain=str(w-res)))
    ranking=sorted([p for p in gaps if Q(p['gain'])>0],key=lambda p:-Q(p['gain']))
    chosen=ranking[:budget]
    return dict(gaps=gaps,selected=[p['index'] for p in chosen],gain=str(sum(Q(p['gain']) for p in chosen)),
                scope='ideal duration sensor per gap, equal costs, independent bounded errors')
