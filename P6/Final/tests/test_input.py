import subprocess,sys,json
from pathlib import Path
import pytest
def cli(s,*args):
    return subprocess.run([sys.executable,'-m','frontier',*args],input=s,text=True,capture_output=True)
@pytest.mark.parametrize('bad',['6000,"value":5000','5000,"value":6000','NaN','Infinity','-Infinity','1e999'])
def test_invalid(bad):
    p=cli(Path('examples/duration.json').read_text().replace('6000',bad))
    assert p.returncode and not p.stdout
    assert ('Duplicate' if 'value' in bad else 'Nonfinite') in p.stderr
def test_replay_duplicate():
    p=cli(Path('examples/decay.json').read_text())
    assert p.returncode==0 and cli(p.stdout,'replay').returncode==0
    q=cli('{"result":{},'+p.stdout[1:],'replay')
    assert q.returncode and 'Duplicate' in q.stderr
