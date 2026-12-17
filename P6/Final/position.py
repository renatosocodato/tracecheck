"""Exploratory checks after observing the matched results. No refit."""
from matched_score import score
from paired import MODES,OPTIONS,label
from studies.lexicon import lexicon
import numpy as np,json
from pathlib import Path

def diagnostic():
    report,groups=score()
    by_mode=[sorted(g,key=lambda r:MODES.index(r['mode'])) for g in groups]
    gold=np.array([[r['gold'] for r in g] for g in by_mode])
    assert np.all(gold[::2]==gold[1::2])
    ids=[label(v) for v in OPTIONS]
    ref=np.array([[ids.index(v) for v in row] for row in gold]).reshape(32,2,5)
    results={}
    for arm in 'AB':
        response=np.array([[ids.index(r[arm]) for r in g] for g in by_mode]).reshape(32,2,5)
        slots=[sum(r['gold']==ids[r['menu'][(i+4*(arm=='B'))%8]] for g in groups for r in g) for i in range(8)]
        assert slots==[40]*8
        rng=np.random.default_rng(16122026)
        perm=rng.random((10000,32,5)).argsort(axis=2)
        assert np.all(np.sort(perm,axis=2)==np.arange(5))
        # Preserve joint EN/PT predictions and a family's observed option frequencies.
        shuffled=np.take_along_axis(response[None],perm[:,:,None,:],axis=3)
        counts=(shuffled==ref).sum(axis=(1,2,3))
        observed=int((response==ref).sum())
        assert observed==report["arms"][arm]["joint"]
        results[arm]=dict(observed=observed,fixed_letter=slots,expected_uniform=40,
                family_shuffle_mean=float(counts.mean()),range95=np.percentile(counts,[2.5,97.5]).tolist(),
                excess_over_fixed=observed-40,fraction_at_least=float((counts>=observed).mean()))
    for flag,k in [(True,'change'),(False,'retain')]:
        pairs=[[r for r in g if r['mode'] in r['pair']] for g in groups if g[0]['flip']==flag]
        results[k]=dict(lexical_exact=sum(all(lexicon(r['text'])==r['mode'] for r in pair) for pair in pairs),
            **{arm+'_mode':sum(all(r[arm+'mode'] for r in pair) for pair in pairs) for arm in 'AB'})
    return results
if __name__=='__main__':
    output=diagnostic()
    Path('results/position.json').write_text(json.dumps(output,indent=2)+'\n')
    print(output)
