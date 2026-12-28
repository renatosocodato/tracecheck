"""Recompute the sixth round offline without changing the archived results."""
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
        root = dest/'portfolio/round6'

        def run(folder, script, *args):
            subprocess.run([sys.executable, '-B', script, *args], cwd=root/folder,
                           check=True, stdout=subprocess.DEVNULL)

        files = ['VELMA/cases.json','VELMA/summary.json','VELMA/joint.json',
                 'LIMEN/regions.csv','LIMEN/policies.json','LIMEN/replay.csv',
                 'bound/tight.csv','bound/stress.csv','SIEVE/summary.csv','SIEVE/repeat_summary.csv']
        files.extend(f'{name}/result.svg' for name in ('VELMA','LIMEN','SIEVE','bound'))
        for path in files:
            (root/path).unlink()
        binary = Path(tmp)/'cut'
        subprocess.run(['c++','-std=c++17','-O3',root/'bound/test_cut.cpp','-o',binary],check=True)
        assert subprocess.check_output([binary]) == (root/'bound/cut.csv').read_bytes()
        run('bound','run.py')
        for folder, test in [('VELMA','test_run.py'), ('LIMEN','test_limen.py')]:
            run(folder,'run.py')
            run(folder,test)
        for source,summary in [('timing.csv','summary.csv'),('repeat.csv','repeat_summary.csv')]:
            run('SIEVE','run.py','--archive',source,'--check','--summary',summary)
        run('.', 'plots.py')
        for path in files:
            assert (root/path).read_bytes() == (HERE/path).read_bytes(), path
        print(len(files), 'files reproduced exactly')


if __name__ == '__main__':
    replay()
