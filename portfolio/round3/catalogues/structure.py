"""Cross-check catalogue changes without evaluating the time-series generator."""
import csv
from collections import Counter
from itertools import combinations
from pathlib import Path

HERE=Path(__file__).resolve().parent


def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    with (HERE/'gains.csv').open() as f:
        archive={(r['times'],r['nodes'],r['phase'],frozenset(r['catalog'].split('+'))):r
                 for r in csv.DictReader(f)}
    seen=set()
    out=Counter()
    with (HERE/'scores.csv').open() as f:
        reader=csv.reader(f)
        cats=[frozenset(s.split('+')) for s in next(reader)[3:]]
        assert len(set(cats))==120
        edges={c:[d for d in cats if len(d)==len(c)+1 and c<d] for c in cats}
        for row in reader:
            case=tuple(row[:3])
            assert case not in seen
            seen.add(case)
            values={c:tuple(map(int,s.split(':'))) for c,s in zip(cats,row[3:],strict=True)}
            winning={c for c,(fixed,adaptive) in values.items() if fixed>adaptive}
            for c,(fixed,adaptive) in values.items():
                assert 0<=adaptive<=fixed<=5
                assert fixed==min(values[frozenset(pair)][0] for pair in combinations(c,2))
                assert (c in winning)==((*case,c) in archive)
                out['cases',len(c)]+=1
                if c in winning:
                    rec=archive[*case,c]
                    assert int(rec['minimal'])==int(not any(d<c for d in winning))
                    assert (fixed,adaptive)==(int(rec['fixed']),int(rec['adaptive']))
                    assert any(len(d)==3 and d<=c and values[d]==values[c] for d in winning)
                    out['gains',len(c)]+=1
                for d in edges[c]:
                    u,v=values[d]
                    assert u<=fixed and v<=adaptive
                    if c in winning:
                        added=next(iter(d-c))
                        field='kept_on_add' if d in winning else 'lost_on_add'
                        assert added in rec[field].split()
                        out['fixed_delta',fixed-u,'adaptive_delta',adaptive-v]+=1
            if (case[0],case[1],case[2])==('1123','33334','0.5'):
                c=frozenset(['D','BC','CD'])
                print('example',values[c],[(next(iter(d-c)),values[d]) for d in edges[c]])
    assert len(seen)==5184
    print(out)


if __name__=="__main__":
    main()
