import json,subprocess,sys
from pathlib import Path
from tracecheck.advice import suggest

def call(*args,code=0):
    out=subprocess.run([sys.executable,'-m','tracecheck',*args],capture_output=True,text=True)
    assert out.returncode==code,out.stderr
    return out.stdout

def test_workflow(tmp_path):
    p='examples/claim.json'
    result=call('verify',p)
    assert json.loads(result)['result']['verdict']=='supported'
    f=tmp_path/'saved.json'
    f.write_text(result)
    assert json.loads(call('replay',f))['matches']
    f.write_text(result.replace('"supported"','"contradicted"'))
    assert not json.loads(call('replay',f,code=1))['matches']
    assert json.loads(call('bounds',p,'--rate','2'))['limits']==['3','16']
    call('bounds',p,'--rate','1',code=2)
    assert json.loads(call('suggest',p))['requires_confirmation']
    call('route',p,'--weights','does-not-exist',code=2)
    f.write_text('{}\n'+json.dumps(json.load(open(p)))+'\n')
    assert [json.loads(v)['ok'] for v in call('batch',f,code=2).splitlines()]==[False,True]

def test_no_features():
    result=suggest('🌍')
    assert result['label']=='unknown' and not result['overlap']
