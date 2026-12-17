from fractions import Fraction as Q
import itertools
from copy import deepcopy
from pathlib import Path
import pytest
from tracecheck.exact import Trace, InputError, METHODS, verify, certify, replay, measure, loads, parse_number, convert
from tracecheck.bounds import bounds,minimum_speed,speed_report

CASE=loads(Path('examples/claim.json').read_text())

def trace(xs,band=(0,2),times=None):
    return Trace.read(dict(time=times or list(range(len(xs))),signal=list(xs),band=list(band),unit='frame'))

def test_example():
    out=verify(CASE)
    assert [v['duration'] for v in out['alternatives'].values()]==['6','2','9/2']
    assert out['verdict']=='supported'
    assert verify(dict(CASE,method='ambiguous'))['verdict']=='clarify'
    assert verify(dict(CASE,method='unsupported'))['verdict']=='outside_scope'
    assert verify(dict(CASE,amplitude_error='1/2'))['verdict']=='unresolved'
    assert verify(dict(CASE,claim={'value':'1/10','unit':'min'}))['verdict']=='supported'

@pytest.mark.parametrize('bad',[1.2,True,None,'NaN','1.','1/0','9e-4',{},[],str(10**12)])
def test_bad_number(bad):
    with pytest.raises(InputError):parse_number(bad)

@pytest.mark.parametrize('s',['{"x":0,"x":1}','{"v":NaN}','{"v":2.25}'])
def test_bad_json(s):
    with pytest.raises(InputError):loads(s)

@pytest.mark.parametrize('edit',[{'time':[0,0,1]},{'signal':[1]},{'band':[4,2]},{'unit':'hour'},{'time':[0,1,1,3,4,5,6]}])
def test_bad_trace(edit):
    with pytest.raises(InputError):Trace.read(dict(CASE['trace'],**edit))

def test_incompatible_units():
    with pytest.raises(InputError):convert(1,'frame','s')
    with pytest.raises(InputError):verify(dict(CASE,claim=dict(value=1,unit='frame')))

def test_replay():
    bundle=certify(CASE)
    assert replay(bundle)
    tampered=deepcopy(bundle)
    tampered['result']['alternatives']['hold']['duration']='8'
    assert not replay(tampered)
    tampered=deepcopy(bundle)
    tampered['record']['instruction']='Time?'
    assert not replay(tampered)

def test_linear_crossings_and_closed_edges():
    for values, expected in [([-1,3],[0,0,Q(1,2)]),([3,-1],[0,0,Q(1,2)]),([2,2],[1,1,1]),
                            ([0,-1],[1,0,0]),([-1,0],[0,0,0]),([0,2],[1,1,1])]:
        z=trace(values)
        assert [measure(z,k)[0] for k in METHODS]==expected

def test_time_reversal_and_translation():
    for xs in itertools.product((-1,0,1,2,3),repeat=3):
        base=trace(xs,times=[1,3,8])
        rev=trace(xs[::-1],times=[0,5,7])
        shifted=trace([v+11 for v in xs],(11,13),[2,6,16])
        for k in METHODS:
            d=measure(base,k)[0]
            assert measure(shifted,k)[0]==2*d
            if k!='hold':assert measure(rev,k)[0]==d
        assert measure(base,'hold')[0]-measure(base,'span')[0]==sum(
            dt for x,y,dt in zip(xs,xs[1:],[2,5]) if 0<=x<=2 and not 0<=y<=2)

def test_envelope_contains_perturbations():
    for xs in itertools.product((-1,0,1,2,3),repeat=2):
        z=trace(xs)
        for k in METHODS:
            low=measure(z,k,Q(-1))[0];high=measure(z,k,Q(1))[0]
            for shift in itertools.product((-1,0,1),repeat=2):
                perturbed=trace([x+s for x,s in zip(xs,shift)])
                assert low<=measure(perturbed,k)[0]<=high

def test_speed_limit():
    result=speed_report(CASE['trace'],2)
    assert result['limits']==['3','16']
    assert result['necessary_rate']=='2'
    with pytest.raises(InputError):speed_report(CASE['trace'],'1.999')
    with pytest.raises(InputError):speed_report(CASE['trace'],-1)
    assert speed_report(dict(CASE['trace'],signal=[3]*7),0)['limits']==['19','19']

@pytest.mark.parametrize('band',[(0,0),(0,1),(0,2)])
def test_bounds_against_independent_path_search(band):
    # Every feasible midpoint on a half-unit lattice yields another admissible path.
    for x,y in itertools.product(range(-2,5),repeat=2):
        z=trace([x,y],band,[0,2])
        for v in (Q(0),Q(1),Q(2),Q(4)):
            if v<minimum_speed(z):continue
            (lower,_),(upper,_)=bounds(z,v)
            for m in range(2*max(x-v,y-v).__int__(),2*min(x+v,y+v).__int__()+1):
                path=trace([x,str(Q(m,2)),y],band)
                assert lower<=measure(path,'linear')[0]<=upper

def test_multiple_gaps_witnesses():
    for xs in itertools.product((-1,0,1,2,3),repeat=3):
        z=trace(xs,times=[0,2,5])
        lo,hi=bounds(z,minimum_speed(z))
        wider=bounds(z,minimum_speed(z)+Q(1,2))
        assert wider[0][0]<=lo[0]<=measure(z,'linear')[0]<=hi[0]<=wider[1][0]
