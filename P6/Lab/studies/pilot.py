import os,sys,time,json
from pathlib import Path
from tracecheck.router import Local
from studies.weights import FILES
for name,p in [('small',Path('../../P5/model.gguf')),('large',Path(os.environ['TMPDIR'])/'tracecheck-qwen7-p6'/next(iter(FILES)))]:
    t=time.time()
    model=Local(p)
    print(name,'startup',time.time()-t,flush=True)
    for i in [0,0,1,1]:
        assert model.model.n_tokens>=0
        out=model.score('Use the value at the beginning of each interval to determine how many seconds count.' if i==0 else 'Qual o tempo total dentro da faixa?',i)
        print(name,json.dumps(out),flush=True)
    del model
