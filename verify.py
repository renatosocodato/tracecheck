"""Reproduce all generations of evidence in an isolated temporary copy."""
from pathlib import Path
import hashlib, json, os, shutil, subprocess, sys, tempfile
if not __debug__:sys.exit('Run without -O')
root=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text())
def run(folder,*args):
    env=dict(os.environ,PYTHONPATH='.:../Lab',PYTHONNOUSERSITE='1',PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',
             OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1')
    proc=subprocess.run([sys.executable,*args],cwd=folder,env=env,capture_output=True,text=True)
    if proc.returncode:sys.exit(proc.stdout[-1200:]+proc.stderr[-1800:])
    print(args[-1],proc.stdout.strip().splitlines()[-1][:98] if proc.stdout else 'OK',flush=True)
files={}
for line in (root/'SHA256SUMS').read_text().splitlines():
    h,name=line.split('  ',1)
    assert (root/name).resolve().is_relative_to(root) and sha(root/name)==h,name
    files[name]=h
print(len(files),'matching files')
with tempfile.TemporaryDirectory() as tmp:
    for name in files:
        dest=Path(tmp)/name
        dest.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(root/name,dest)
    lab=Path(tmp)/'P6/Lab'
    final=lab.parent/'Final'
    run(lab,'-m','pytest','-q','tests')
    for module in ['studies.limited','studies.counterfactual','studies.consensus','retrieval.summary','challenge.score','studies.build_app']:
        run(lab,'-m',module)
    for artifact in ['TraceCheck-Lab.html','reports/metrics.json','reports/counterfactual.json','reports/consensus.json','reports/selectors.json','reports/retrieval.json']:
        assert sha(lab/artifact)==files['P6/Lab/'+artifact],artifact
    run(final,'reproduce.py')
    rows=load(final/'results/decisions.json')
    keys=load(lab/'studies/test_key.json')
    routes=load(lab/'retrieval/routes.json')['cases']
    assert len(rows)==len(keys)==320 and len(set(k['family'] for k in keys.values()))==32
    assert sum(routes[i]['label']==k['mode'] for i,k in keys.items())==217
    assert len({r['uid'] for r in rows})==320
    for r in rows:
        assert r['mode']==keys[r['uid']]['mode']
        for k,v in r['answers'].items():assert r['correct'][k]==int(v==r['gold'])
    asked=[r for r in rows if r['question']]
    rest=[r for r in rows if not r['question']]
    assert len(asked)==282 and all(r['correct']['active'] for r in asked)
    assert sum(r['correct']['active'] for r in rest)==7
    assert sum(r['mode'] in ('ambiguous','unsupported') and not r['answers']['active'].endswith('defer') for r in rest)==19
    assert sum(r['correct']['verified'] for r in rows)==60
    assert (282+38*60/320)==load(final/'results/controls.json')['random_expected']
    print('Both exhibits, fourteen result files and the clarification breakdown reproduced.')
    pairs=Path(tmp)/'pairs'
    run(pairs,'-m','pytest','-q','test_pairs.py')
    run(pairs,'view.py')
