"""Exploratory solver controls proposed after scoring. No further inference."""
from score_agents import read,Claim,Answer,check,gold,mean,paired
from studies.lexicon import lexicon
from pathlib import Path
import json
from tracecheck.router import MODES

def run():
    rows=read('results/decisions.json')
    claims={r['uid']:Claim(**r) for r in read('inputs.json')}
    families=sorted({r['family'] for r in rows})
    extra=['lexical','first','placebo','critic']
    for r in rows:
        c=claims[r['uid']]
        truth=gold(c,r['mode'])
        for arm in extra:
            a=Answer(lexicon(c.text),'defer') if arm=='lexical' else Answer(*r['answers'][arm].split())
            v=check(c,a).verified
            r['correct'][arm+'_exact']=int(v==truth)
        assert r['correct']['critic_exact']==r['correct']['verified']
        if r['question']:assert r['correct']['active']
    def delta(a,b):
        return paired([mean(r['correct'][a]-r['correct'][b] for r in rows if r['family']==f) for f in families])
    contrasts=[('placebo_exact','placebo'),('critic_exact','placebo_exact'),('critic_exact','first_exact'),('lexical_exact','critic_exact')]
    auto=[r for r in rows if not r['question']]
    out=dict(exact={a:sum(r['correct'][a+'_exact'] for r in rows) for a in extra},
             deltas={a+'-'+b:delta(a,b) for a,b in contrasts},
             unqueried=dict(n=len(auto),correct=sum(r['correct']['active'] for r in auto),
                 unsafe=sum(r['mode'] in MODES[3:] and not r['answers']['active'].endswith('defer') for r in auto)),
             random_expected=len(rows)-len(auto)+len(auto)*mean(r['correct']['verified'] for r in rows))
    Path('results/controls.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)
if __name__=='__main__':run()
