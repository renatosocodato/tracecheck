from paired import *
from matched_run import plan
from matched_score import score
from pathlib import Path
import json

def test_controls():
    groups,report=dataset()
    assert report['matched']==dict(trace_only=64,denominator_only=64,nearest=64,text_lexical=225)
    assert report['old']['uniform_joint']==40
    assert len({r['uid'] for g in groups for r in g})==320
    for g in groups:
        assert len({tuple(r['menu']) for r in g})==1
        assert len({r['mode'] for r in g})==5
        assert sum(r['gold'].endswith(' supported') for r in g)==1
        assert sum(r['gold'].endswith(' contradicted') for r in g)==2
        assert len({prompt(r,'A')[0].split('<|im_start|>user')[0] for r in g})==1
def test_permutation_and_repeat():
    _,jobs=plan()
    look={(i,k):(h,t) for i,k,h,t in jobs}
    for (i,k),(h,t) in look.items():
        if k=='repeat':assert (h,t)==look[i,'A']
        if k!='A':continue
        other=look[i,'B'][1]
        assert t.split('<|im_start|>user')[1]==other.split('<|im_start|>user')[1]
        x=t.split('<|im_end|>')[0].splitlines();y=other.split('<|im_end|>')[0].splitlines()
        changed=[(a[3:],b[3:]) for a,b in zip(x,y,strict=True) if a!=b]
        assert len(changed)==8
        assert all(changed[j][0]==changed[(j+4)%8][1] for j in range(8))
def test_published_scores():
    report,groups=score()
    assert read('results/matched.json')==report
    for arm in ['A','B']:
        for flag,name in [(True,'change'),(False,'retain')]:
            pairs=[[r for r in g if r['mode'] in r['pair']] for g in groups if g[0]['flip']==flag]
            assert len(pairs)==32
            assert all((a['gold'].split()[1]!=b['gold'].split()[1])==flag for a,b in pairs)
            assert report['arms'][arm]['pairs'][name]['both']==sum(a[arm]==a['gold'] and b[arm]==b['gold'] for a,b in pairs)
