import json,pytest,random
from pathlib import Path
from frontier.__main__ import bundle,replay
from frontier.agents import Claim,Question,ask,request,Answer,resolve
from frontier.design import *
from frontier.witness import audit
from frontier.transfer import cones,decay
from tracecheck.exact import InputError
def example():
    return json.loads(Path('examples/duration.json').read_text())
def test_tampering():
    b=bundle(example())
    assert replay(b)
    r=b['result']
    assert r['opposing']['supported']=='hold'
    r['continuous']['witnesses']['support']['path'][0][1]='7'
    assert not replay(b)
    b=bundle(example())
    b['result']['alternatives']['hold']['evidence'][0][2]='99'
    assert not replay(b)
    assert bundle(dict(example(),modes=['hold']))['result']['decision']=='all-supported'
def test_canary():
    c=Claim(**json.loads(Path('inputs.json').read_text())[0])
    assert ask(Question(c.uid)) in ['hold','span','linear','ambiguous','unsupported']
    import subprocess
    with pytest.raises(subprocess.CalledProcessError):ask(Question(c.uid,'gold_CANARY'))
    a=Answer('hold','supported')
    for role in ['first','blind']:
        assert request(c,role,a)==request(c,role,Answer('unsupported','defer'))
    subset={'first':a,'blind':a,'critic':a}
    assert not resolve(c,subset,lambda q:pytest.fail())[1]
    subset['blind']=Answer('span','contradicted')
    log=[]
    actions,asked=resolve(c,subset,lambda q:log.append(q) or 'ambiguous')
    assert asked and log==[Question(c.uid)] and actions['active'].verdict=='defer'
def test_design():
    c=example()['record']
    for v,s in [(-1,None),(1,None),(2,[1]),(2,[])]:
        with pytest.raises((InputError,ValueError)):design(c,v,s)
    r=design(c,2)
    assert r['best']==[]
    t=Trace.read(c['trace'])
    for row in r['options']:
        s=Q(row['time']);i=next(i for i,v in enumerate(t.time) if v>s)
        def remaining(z):
            tr=Trace(t.time[:i]+(s,)+t.time[i:],t.signal[:i]+(z,)+t.signal[i:],t.low,t.high,t.unit)
            lo,hi=bounds(tr,Q(2))
            return hi[0]-lo[0]
        assert remaining(Q(row['worst_signal']))==Q(r['initial'])
        xs=sorted(map(Q,row['knots']))
        avg=sum(remaining((l+h)/2)*(h-l) for l,h in zip(xs,xs[1:]))/(xs[-1]-xs[0]) if xs[0]!=xs[-1] else remaining(xs[0])
        assert Q(r['initial'])-avg==Q(row['expected_gain'])
    c['trace']=dict(time=[0,2,4],signal=[1]*3,band=[0,2],unit='s')
    assert design(c,0)['initial']=='0'
    assert design(c,2)['uniform_best']==['1','3']
def test_random_paths():
    rng=random.Random(920)
    for _ in range(100):
        p=[(Q(0),Q(rng.randint(-2,3)))]
        for i in range(1,7):p.append((Q(i),p[-1][1]+rng.randint(-2,2)))
        t=Trace(tuple(s for s,x in p[::2]),tuple(x for s,x in p[::2]),Q(0),Q(2),'s')
        l,u=bounds(t,Q(2))
        d,e=audit(t,Q(2),p)
        assert l[0]<=d<=u[0] and e<=d
def test_conflicts():
    assert cones([[1,0,0],[1,1,0]],1,1)['status']=='inconsistent'
    assert decay(1,[0,1],[[0,2,0]],1)['status']=='inconsistent'
    assert decay(1,[0,1],[[1,-1,0]],1)['status']=='inconsistent'
def test_integrator():
    from frontier.design import integrating
    c=example()['record']
    e=['1/4',0,1,'1/2',1,5]
    for k in range(7):
        result=integrating(c,2,e,k)
        gains=[]
        for g in result['gaps']:
            a,b=map(Q,g['limits']);err=Q(g['error'])
            widths=[]
            for j in range(9):
                duration=a+(b-a)*j/8
                for d in range(-4,5):
                    reading=duration+err*d/4
                    widths.append(min(b,reading+err)-max(a,reading-err))
            assert max(widths)==Q(g['residual'])
            gains.append(b-a-max(widths))
        assert all(gains[i]>0 for i in result['selected'])
        assert Q(result['gain'])==max(sum(x) for x in combinations(gains,k))
def test_live_interface():
    from review_claim import review
    def stub(model,c,role,previous):
        return dict(answer=dict(mode='linear' if role=='blind' else 'span',verdict='supported'))
    result=review(example()['record'],None,lambda q:'hold',stub)
    assert result['asked'] and result['original']=='clarify'
    assert result['actions']['verified']==dict(mode='span',verdict='contradicted')
    assert result['actions']['active']==dict(mode='hold',verdict='supported')
