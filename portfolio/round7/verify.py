"""Recompute the seventh round offline without changing the archived results."""
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent


def replay():
    if not __debug__:
        raise RuntimeError("Run without -O")
    for line in (HERE/'VELMA/freeze.sha256').read_text().splitlines():
        digest, name = line.split()
        assert hashlib.sha256((HERE/'VELMA'/name).read_bytes()).hexdigest() == digest
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp)/'repo'
        shutil.copytree(HERE.parents[1], dest, ignore=shutil.ignore_patterns('.git', '__pycache__'))
        root = dest/'portfolio/round7'

        def run(folder, script, *args):
            subprocess.run([sys.executable, '-B', script, *args], cwd=root/folder,
                           check=True, stdout=subprocess.DEVNULL)

        files = ['VELMA/cases.json','VELMA/summary.json','VELMA/joint.json',
                 'LIMEN/results.csv','LIMEN/policies.json','LIMEN/cuts.csv',
                 'irregular/certificate.json','irregular/phase.csv','irregular/sensitivity.csv']
        files.extend(f'SIEVE/{prefix}{table}.csv' for prefix in ('','repeat_')
                     for table in ('summary','pairs','curves'))
        files.extend(f'{name}/result.svg' for name in ('VELMA','LIMEN','SIEVE','irregular'))
        for path in files:
            (root/path).unlink()
        binary = Path(tmp)/'probe'
        subprocess.run(['c++','-std=c++17','-O3',root/'irregular/probe.cpp','-o',binary],check=True)
        probe=subprocess.run([binary],capture_output=True,check=True)
        assert probe.stdout==(root/'irregular/candidates.txt').read_bytes()
        assert probe.stderr==(root/'irregular/search_counts.txt').read_bytes()
        run('irregular','run.py')
        for folder, test in [('VELMA','test_run.py'), ('LIMEN','test_limen.py')]:
            run(folder,'run.py')
            run(folder,test)
        for source,prefix in [('timing.jsonl',''),('repeat.jsonl','repeat_')]:
            run('SIEVE','run.py','--archive',source,'--check','--summary',prefix+'summary.csv',
                '--curves',prefix+'curves.csv','--pairs',prefix+'pairs.csv')
        run('.', 'plots.py')
        for path in files:
            assert (root/path).read_bytes() == (HERE/path).read_bytes(), path
        print(len(files), 'files reproduced exactly')


if __name__ == '__main__':
    replay()
