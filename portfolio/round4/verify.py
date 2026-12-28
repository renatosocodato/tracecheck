"""Recompute the fourth round offline without changing the archived results."""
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
        root = dest/'portfolio/round4'

        def run(folder, script, *args):
            subprocess.run([sys.executable, '-B', script, *args], cwd=root/folder,
                           check=True, stdout=subprocess.DEVNULL)

        files = ['VELMA/cases.json','VELMA/summary.json','VELMA/joint.json',
                 'LIMEN/certificates.json','LIMEN/phase.csv','LIMEN/pieces.csv',
                 'trios/certificates.json','trios/phase.csv']
        files.extend(f'{name}/result.svg' for name in ('VELMA','LIMEN','SIEVE','trios'))
        for path in files:
            (root/path).unlink()
        binary = Path(tmp)/'search'
        subprocess.run(['c++','-std=c++17','-O3',root/'trios/search.cpp','-o',binary],check=True)
        for args, name in [([], 'hits.txt'), (['grid'], 'grid.txt'), (['pilot'], None)]:
            output = subprocess.check_output([binary,*args])
            expected = (root/'trios'/name).read_bytes() if name else b''
            assert output == expected, args
        for folder, test in [('VELMA','test_run.py'), ('LIMEN','test_limen.py'),
                             ('trios','phase.py')]:
            run(folder,'run.py')
            run(folder,test)
        run("VELMA","positions.py")
        for source in ('timing.csv','repeat.csv'):
            run('SIEVE','run.py','--archive',source,'--check')
        run('.', 'plots.py')
        for path in files:
            assert (root/path).read_bytes() == (HERE/path).read_bytes(), path
        print(len(files), 'files reproduced exactly')


if __name__ == '__main__':
    replay()
