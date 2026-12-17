"""Optional local re-encoding check using the historical encoder environment."""
from retrieval.compat import embed
from studies.freeze import digest
from pathlib import Path
import numpy as np,sys,json
lab=Path('../Lab')
records=embed.load(lab/'studies/cal.json')+embed.load(lab/'studies/test.json')
vectors=np.load(lab/'retrieval/vectors.npy',allow_pickle=False)
encoder=embed.Embed(Path(sys.argv[1]))
checks=[]
for split,subset in [('cal',range(80)),('test',range(80,400))]:
    for language in ['en','pt']:
        key=embed.load(lab/f'studies/{split}_key.json')
        pool=[i for i in subset if key[records[i]['id']]['language']==language]
        for i in sorted(pool,key=lambda i:digest(records[i]))[:2]:
            diff=float(np.max(np.abs(encoder(records[i]['text'])-vectors[i])))
            assert diff<=1e-6
            checks.append([split,language,records[i]['id'],diff])
print(json.dumps(checks))
