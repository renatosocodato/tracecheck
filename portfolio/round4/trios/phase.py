"""Cross-check full and reduced catalogues at every possible change of sensor phase."""
import csv
import json
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from LIMEN.run import build, leaves, score, S


def main():
    grid = json.loads((HERE/'certificates.json').read_text())['grid']
    with (HERE/'phase.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(['trial','tick_80','kind','fixed','adaptive','best_trio','gain_needs_four'])
        for case in grid:
            windows = list(case['costs'])
            models = build(dict(times=list(map(int,case['times_s'])), nodes=case['nodes'], catalog=windows))
            tau = [round(t*S) for t in case['thresholds_s']]
            assert all(t%(S//20)==0 for t in tau)
            for i in range(80):
                branches = leaves(models,i*S//80)
                fixed,adaptive,_ = score(branches,tau)
                trio = min(score([b for b in branches if x not in b[:2]],tau)[1] for x in windows)
                assert adaptive<=trio<=fixed
                if i==40:
                    assert (fixed,adaptive,trio)==(3,2,3)
                out.writerow([case['trial'],i,'open' if i%2 else 'point',
                              fixed,adaptive,trio,int(adaptive<trio==fixed)])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
