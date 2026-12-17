from compare import compare,e5,score,verdict,read
from compare_run import sealed
from collections import Counter

def test_same_requests():
    small,large,jobs,old=sealed()
    assert {k for k in small if small[k]!=large[k]}=={'model'}
    assert len({k for _,_,k,_ in jobs})==640
    assert all(o['request']!=j[2] for o,j in zip(old,jobs))

def test_ridge_and_oracle():
    pred=e5()
    _,groups=score()
    cases=sum(groups,[])
    assert set(pred)=={r['uid'] for r in cases}
    defined=[r for r in cases if r['mode'] in ['hold','span','linear']]
    assert len(defined)==192 and all(verdict(r,r['mode'])==r['gold'] for r in defined)
    assert sum(verdict(r,pred[r['uid']])==r['gold'] for r in cases)==217

def test_checkpoint_evidence():
    data,groups=compare()
    assert data==read('results/comparison.json')
    assert data['repeat']['passed']
    for model,x,y in [('small','A','B'),('large','LA','LB')]:
        out=data[model]
        assert out['stable_correct']+out['fixes']==data['arms'][y]['joint']
        assert out['stable_correct']+out['breaks']==data['arms'][x]['joint']
        assert out['changed']==sum(out[k] for k in ['fixes','breaks','wrong_to_different_wrong'])
        assert sum(data['letters'][x].values())==320
    assert data['cost']['small']['tokens']==data['cost']['large']['tokens']

def test_posthoc_menu_agreement():
    _, groups = compare()
    rows = sum(groups, [])
    truth = lambda r: r['gold'].split()[1]
    assert Counter(map(truth, rows)) == dict(supported=64, contradicted=128, defer=128)
    for arm, hits in [('A', (11,12,8)), ('LA', (31,12,16)),
                      ('B', (18,10,8)), ('LB', (30,10,16)),
                      ('ridge', (127,90)), ('lex', (113,112))]:
        c = Counter(truth(r) for r in rows if r[arm] == r['gold'])
        if arm in ('lex','ridge'):
            assert (c['supported'] + c['contradicted'], c['defer']) == hits
        else:
            assert (c['supported'], c['contradicted'], c['defer']) == hits
    retained = [[r for r in g if r['mode'] in r['pair']] for g in groups if not g[0]['flip']]
    assert len(retained) == 32
    assert all(list(map(truth, pair)) == ['contradicted']*2 for pair in retained)

    selected = [r for r in rows if truth(r) != 'defer' and
                all(r[k].split()[0] == r['mode'] for k in ('LA','LB'))]
    assert len(selected) == 108
    for label, families, counts in [
        ('contradicted', 30, dict(AB=56, A=9, B=8, neither=0)),
        ('supported', 19, dict(AB=22, A=7, B=6, neither=0))]:
        subset = [r for r in selected if truth(r) == label]
        assert len({r['family'] for r in subset}) == families
        assert len(subset) == sum(counts.values())
        accepted = Counter(''.join(k for k in 'AB' if r['L'+k].endswith(' supported'))
                           or 'neither' for r in subset)
        assert all(accepted[key] == n for key, n in counts.items())

    stable_hits = [r for r in rows if r['LA'] == r['LB'] == r['gold']]
    assert len(stable_hits) == 26
    assert Counter(map(truth, stable_hits)) == dict(supported=22, defer=4)
    assert sum(r['LA'] != r['LB'] for r in rows) == 209
