"""Sharp residence bounds under a user-supplied Lipschitz bound and exact observations."""
from fractions import Fraction as Q
from .exact import InputError, Trace, exact, parse_number
from .reference import partition


def minimum_speed(trace):
    return max(abs(v-u)/(b-a) for a,b,u,v in zip(trace.time,trace.time[1:],trace.signal,trace.signal[1:]))


def _extreme(x,y,t,lo,hi,speed,upper):
    """Return duration and a path in local time. No derivative constraint at knots."""
    if abs(y-x) > speed*t:
        raise InputError("The speed bound is inconsistent with a measured step.")
    flat = [(Q(0),x),(t,y)]
    if not speed:
        return (t if lo <= x <= hi else Q(0)),flat
    a,b = (min(hi,max(lo,z)) for z in (x,y))
    left = (a-lo+b-lo)/speed
    right = (hi-a+hi-b)/speed
    if upper:
        entry, exit_time = abs(x-a)/speed, t-abs(y-b)/speed
        duration = max(Q(0),exit_time-entry)
        if duration == 0:
            return duration,flat
        path = [(Q(0),x),(entry,a),(exit_time,b),(t,y)]
    else:
        duration = min(t,left,right)
        if x!=a:
            # Remain outside as long as possible, then traverse at full speed.
            path = [(Q(0),x),(t-abs(y-x)/speed,x),(t,y)]
        elif y!=b:
            path = [(Q(0),x),(abs(y-x)/speed,y),(t,y)]
        elif duration == t:
            path = flat
        else:
            edge,sign=(lo,-1) if left<=right else (hi,1)
            arrive,leave=abs(x-edge)/speed,t-abs(y-edge)/speed
            mid=(arrive+leave)/2
            path=[(Q(0),x),(arrive,edge),(mid,edge+sign*speed*(mid-arrive)),(leave,edge),(t,y)]
    return duration,list(dict.fromkeys(path))


def _verify_path(trace,speed,total,path):
    time,signal=zip(*path)
    samples=dict(path)
    if any(samples.get(t)!=x for t,x in zip(trace.time,trace.signal)):
        raise ArithmeticError("Witness misses a measurement.")
    if any(b<=a or abs(y-x)>speed*(b-a) for (a,x),(b,y) in zip(path,path[1:])):
        raise ArithmeticError("Witness violates the assumed rate limit.")
    integral=sum((v-u for _,u,v in partition(time,signal,trace.low,trace.high,"linear")),Q(0))
    if integral != total:
        raise ArithmeticError("Witness integral mismatch.")


def bounds(trace,speed):
    if speed < 0:
        raise InputError("Maximum rate cannot be negative.")
    out=[]
    for upper in (False,True):
        path=[]
        total=Q(0)
        for i,(a,b) in enumerate(zip(trace.time,trace.time[1:])):
            value,piece=_extreme(trace.signal[i],trace.signal[i+1],b-a,trace.low,trace.high,speed,upper)
            total+=value
            path.extend((a+t,x) for t,x in piece[1 if i else 0:])
        _verify_path(trace,speed,total,path)
        out.append((total,path))
    if not 0<=out[0][0]<=out[1][0]<=trace.time[-1]-trace.time[0]:
        raise ArithmeticError("Inconsistent bounds.")
    return out


def speed_report(trace_obj,maximum):
    trace=Trace.read(trace_obj)
    speed=parse_number(maximum)
    extremes=bounds(trace,speed)
    return dict(max_rate=exact(speed),unit=trace.unit,necessary_rate=exact(minimum_speed(trace)),
                limits=[exact(v) for v,_ in extremes],
                paths=[[[exact(t),exact(y)] for t,y in path] for _,path in extremes])
