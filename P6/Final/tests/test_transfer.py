from frontier.transfer import *
from pathlib import Path
import math,json,pytest,numpy as np
@pytest.mark.parametrize('case',json.loads(Path('reviews/5blind.md').read_text().splitlines()[0]))
def test_blind(case):
    kind,*args,expected=case
    result=decay(*args) if kind=='D' else cones(args[1],args[0],args[2])
    if kind=='D':
        x,(l,h),obs,t=args
        k=np.linspace(l,h,100001)
        ok=np.ones(len(k),dtype=bool)
        for s,y,e in obs:ok&=abs(x*np.exp(-s*k)-y)<=e
        if expected is None:assert not ok.any()
    if expected is None:
        assert result['status']=='inconsistent'
        return
    num=lambda pair:[float(Q(v)) for v in pair]
    a,b=num(result['limits'])
    assert np.allclose([a,b],expected,atol=1e-5,rtol=0)
    if kind=='D':
        vals=x*np.exp(-t*k[ok])
        if expected[0]==expected[1]:
            # Exact observation implies k=ln(2), between grid points.
            assert len(vals)==0
            assert all(abs(rate-math.log(2))<1e-9 for rate in num(result['rates']))
        else:
            assert len(vals)>0
            assert np.all((vals>=a-1e-9)&(vals<=b+1e-9))
        L,H=num(result['cones']['limits'])
        assert L-1e-9<=a<=b<=H+1e-9
        for v,r in zip([a,b],map(float,result['witnesses'])):
            assert abs(x*math.exp(-t*r)-v)<1e-9
            assert all(abs(x*math.exp(-s*r)-y)<=e+1e-9 for s,y,e in obs)
        for s,y,e in obs:
            if s:
                l=max(l,math.log(x/(y+e))/s)
                if y>e:h=min(h,math.log(x/(y-e))/s)
        assert np.allclose([l,h],num(result['rates']),atol=1e-9,rtol=0)
    else:
        speed,obs,t=args
        for path in result['paths']:
            p=[tuple(map(Q,r)) for r in path]
            assert all(abs(y-x)<=Q(str(speed))*(j-i) for (i,x),(j,y) in zip(p,p[1:]))
            assert all(abs(dict(p)[s]-Q(str(y)))<=Q(str(e)) for s,y,e in obs)
