"""Offline replay from recorded evidence; run from P6/Final."""
from pathlib import Path
import subprocess,sys,hashlib,os
if not __debug__:sys.exit('Assertions required')
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
for file in ['transfer.sha256','agents.sha256','matched.sha256','controls-plan.sha256','compare.sha256']:
    for line in Path(file).read_text().splitlines():
        h,f=line.split()
        assert sha(f)==h,f
env=dict(os.environ,PYTHONPATH='.:../Lab',OMP_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
files=['results/review_deltas.json','results/comparison.json','results/ridge_pairs.json','results/position.json','results/matched.json','results/controls.json','results/recovery.json','results/ablation.json','results/decisions.json','TraceCheck-Final.html']
initial={p:sha(p) for p in files}
for args in [['-m','pytest','-q','tests'],['recovery.py'],['score_agents.py'],['controls.py'],['matched_score.py'],['position.py'],['compare.py'],['ridge_pairs.py'],['review_deltas.py'],['build.py']]:
    subprocess.run([sys.executable,*args],check=True,env=env)
for p,h in initial.items():
    assert sha(p)==h,p
print('All ten outputs reproduced byte for byte.')
