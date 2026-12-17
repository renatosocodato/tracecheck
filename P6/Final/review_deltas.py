"""Exploratory paired diagnostics requested after reading the 7B results."""
import json
from pathlib import Path
import numpy as np
from compare import compare,estimate

def diagnostics():
    rep,groups=compare()
    output={}
    for arm in 'AB':
        changes={}
        for name,keep,hit,n in [
            ('rule',lambda r:True,lambda r,k:r[k].split()[0]==r['mode'],10),
            ('unauthorized_decision',lambda r:r['gold'].endswith('defer'),lambda r,k:not r[k].endswith('defer'),4)]:
            v=[int(hit(r,'L'+arm))-int(hit(r,arm)) for g in groups for r in g if keep(r)]
            changes[name]=estimate(np.array(v).reshape(32,n).mean(axis=1))
            field='mode' if name=='rule' else 'unsafe'
            assert sum(v)==rep['arms']['L'+arm][field]-rep['arms'][arm][field]
        output[arm]=changes
    return output
if __name__=='__main__':
    data=diagnostics()
    Path('results/review_deltas.json').write_text(json.dumps(data,indent=2)+'\n')
    print(data)
