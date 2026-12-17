"""Recompute shortcuts using only the information named by each control."""
from pathlib import Path
import json
from fractions import Fraction as Q
from frontier.agents import Claim,Answer,request,OPTIONS,MODES
from tracecheck.exact import Trace,measure
from studies.lexicon import lexicon

def read(f):return json.loads(Path(f).read_text())
def totals(trace):
    t=Trace.read(trace)
    return {m:measure(t,m)[0] for m in MODES[:3]}
def nearest(trace,value):
    diff={m:abs(x-Q(value)) for m,x in totals(trace).items()}
    assert list(diff.values()).count(min(diff.values()))==1
    return min(diff,key=diff.get)
def historical():
    inputs={c['uid']:Claim(**c) for c in read('inputs.json')}
    rows=read('results/decisions.json')
    correct=[0,0];den=[0,0];cd=0
    for r in rows:
        c=inputs[r['uid']]
        m=nearest(c.trace,c.value)
        verdict='supported' if totals(c.trace)[m]==Q(c.value) else 'contradicted'
        correct[int(r['mode'] in MODES[3:])]+=int(m+' '+verdict==r['gold'])
        den[int(r['mode']!='linear')]+=int(Q(c.value).denominator>2)
        _,menu=request(c,'critic',Answer(*r['answers']['first'].split()))
        cd+=menu.index(Answer(*r['answers']['critic'].split())) in (2,3)
    assert correct==[184,0] and den==[52,0] and cd==277
    return dict(nearest_defined=correct[0],nearest_undefined=correct[1],denominator_linear=den[0],
                denominator_other=den[1],critic_CD=cd,uniform_joint=len(rows)//len(OPTIONS),uniform_mode=len(rows)//len(MODES))
def controls(blocks):
    assert len(blocks)==64
    report=dict(trace_only=0,denominator_only=0,nearest=0,text_lexical=0)
    for block in blocks:
        assert sorted(r['mode'] for r in block)==sorted(MODES)
        c=block[0]
        assert all((r['trace'],r['value'])==(c['trace'],c['value']) for r in block)
        methods=dict(trace_only=max(totals(c['trace']),key=totals(c['trace']).get),
                     denominator_only='linear' if Q(c['value']).denominator>2 else 'hold',
                     nearest=nearest(c['trace'],c['value']))
        for k,m in methods.items():
            n=sum(m==r['mode'] for r in block)
            assert n==1
            report[k]+=n
        report['text_lexical']+=sum(lexicon(r['text'])==r['mode'] for r in block)
    assert report['text_lexical']>=160
    return report
