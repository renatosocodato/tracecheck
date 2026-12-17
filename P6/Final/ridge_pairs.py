"""Exploratory paired contrast of E5 + calculation versus lexical + calculation."""
import json,itertools
from pathlib import Path
import numpy as np
from compare import score,e5,verdict,lexicon,pair_values,estimate,mean_family

def contrast():
    _,groups=score()
    pred=e5()
    rows=sum(groups,[])
    for r in rows:
        r['ridge']=verdict(r,pred[r['uid']])
        r['lex']=verdict(r,lexicon(r['text']))
    result={'joint':estimate(mean_family([int(r['ridge']==r['gold'])-int(r['lex']==r['gold']) for r in rows]))}
    for flag,k in [(True,'change'),(False,'retain')]:
        diff=pair_values(groups,'ridge',flag)-pair_values(groups,'lex',flag)
        nz=diff[diff!=0]
        ref=[sum(a*b for a,b in zip(nz,signs))*100/16 for signs in itertools.product([-1,1],repeat=len(nz))]
        result[k]=dict(**estimate(diff),swap_reference=np.percentile(ref,[2.5,97.5]).tolist(),
                       better_families=int(sum(diff>0)),worse_families=int(sum(diff<0)))
    return result
if __name__=='__main__':
    data=contrast()
    Path('results/ridge_pairs.json').write_text(json.dumps(data,indent=2)+'\n')
    print(data)
