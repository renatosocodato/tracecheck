"""Recompute the third round offline without changing the archived results."""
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
        root = dest/'portfolio/round3'

        def run(folder, script, *args):
            subprocess.run([sys.executable, '-B', script, *args], cwd=root/folder,
                           check=True, stdout=subprocess.DEVNULL)

        files = ['VELMA/cases.json','VELMA/summary.json','LIMEN/certificates.json',
                 'LIMEN/regions.csv','LIMEN/replay.csv','catalogues/scores.csv',
                 'catalogues/gains.csv','SIEVE/contrasts.csv','SIEVE/repeat_contrasts.csv']
        files.extend(f'{name}/result.svg' for name in ('VELMA','LIMEN','SIEVE'))
        for path in files:
            (root/path).unlink(missing_ok=True)
        for folder, test in [('VELMA','test_run.py'), ('LIMEN','test_limen.py'),
                             ('catalogues','structure.py')]:
            run(folder,'run.py')
            run(folder,test)
        for source, output in [('timing.csv','contrasts.csv'), ('repeat.csv','repeat_contrasts.csv')]:
            run('SIEVE','run.py','--archive',source,'--check','--contrasts',output)
        run('.', 'plots.py')
        for path in files:
            assert (root/path).read_bytes() == (HERE/path).read_bytes(), path
        print(len(files), 'files reproduced exactly')


if __name__ == '__main__':
    replay()
