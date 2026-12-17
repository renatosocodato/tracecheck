from tracecheck.router import MODES,order_at,normalize,prompt
from studies.policy import aggregate,accepts,calibrate,winner
from studies.score import paired,measurements,endpoints
from tracecheck.exact import verify
import pytest

def trials(stable):
    rows=[]
    for i in range(5):
        seq=order_at(i)
        logits=[7. if (a=='span' if stable else j==0) else -2. for j,a in enumerate(seq)]
        p=dict(zip(seq,normalize(logits)))
        rows.append(dict(order=i,logits=logits,prob=[p[k] for k in MODES]))
    return rows

def test_semantic_remap():
    for k in MODES:assert {order_at(i).index(k) for i in range(5)}==set(range(5))
    stable=aggregate(trials(True));unstable=aggregate(trials(False))
    assert stable['label']=='span' and stable['votes']==5 and not stable['unstable']
    assert unstable['unstable'] and unstable['votes']==1
    assert accepts(stable,.95) and not accepts(unstable,0)
    assert not accepts(aggregate(trials(True)[:4]),0)
    bad=trials(True);bad[2]['logits'][1]=123
    with pytest.raises(AssertionError):aggregate(bad)

def test_threshold_deferral():
    hit=dict(label='linear',votes=5,confidence=.93)
    wrong=dict(label='hold',votes=4,confidence=.81)
    assert calibrate([(wrong,'span'),(hit,'linear')])['cut']==.9
    assert not accepts(hit,calibrate([(hit,'span')])['cut'])
    assert not accepts(dict(hit,label='ambiguous'),0)

def test_measures():
    cases=[]
    for i,k in enumerate(MODES):
        row=dict(family=i+1,id='fake',language='pt',mode=k)
        for arm in ['lexical','portable','small','large','small_first','large_first']:row[arm]=k
        for size in ['small','large']:row[size+'_detail']=dict(accept=i<3)
        cases.append(row)
    result,table=endpoints(cases)
    assert result['large']['complete']==10 and result['large_select']['complete_defined']==6
    assert result['large_select']['deferred']==4
    assert paired([0.25]*32)['interval']==[25.,25.]
