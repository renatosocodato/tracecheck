"""Independent shortest paths, direct truth sets and forced-branch checks."""
import argparse
import importlib.util
import json
import unittest
from pathlib import Path
from itertools import product

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
ZONES={'E':range(18,28),'M':range(36,42),'R':range(60,70)}


def sides(s,c):
    return [bit for bit,yes in enumerate((s+s%2>c or s==c,s-s%2<c)) if yes]


def ambiguity(records):
    return sum(len(set().union(*values))>1 for values in zip(*records))


def grouped(tables,x,i,y):
    out={}
    for s,table in tables.items():
        for (u,v,a,b),truth in table.items():
            if v==x:
                u,v,a,b=v,u,b,a
            if (u,a,v)==(x,i,y):
                out.setdefault(b,{})[s]=truth
    return out


class TestBits(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec=importlib.util.spec_from_file_location('reference',ROOT/'portfolio/round5/LIMEN/test_limen.py')
        ref=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ref)
        cls.tables={s:ref.direct(4,s) for zone in ZONES.values() for s in zone}

    def test_policies(self):
        for label,certs in json.loads((HERE/'policies.json').read_text()).items():
            data={s:self.tables[s] for z in label for s in ZONES[z]}
            for mode,cert in certs.items():
                x=cert['first']
                count=total=0
                reachable={(i if u==x else j) for t in data.values() for u,v,i,j in t if x in (u,v)}
                self.assertEqual(reachable,{r['i'] for r in cert['rules']})
                for r in cert['rules']:
                    i,y=r['i'],r['second']
                    seen=[]
                    for j,table in grouped(data,x,i,y).items():
                        group={s:t for s,t in table.items() if r['bit'] in sides(s,r['first_cut'])}
                        if not group:
                            continue
                        seen.append(j)
                        total+=1
                        if str(j) in r['final']:
                            count+=1
                            self.assertGreater(ambiguity(group.values()),2)
                            k=r['final'][str(j)]
                            for b in (0,1):
                                self.assertLessEqual(ambiguity([t for s,t in group.items() if b in sides(s,k)]),2)
                        else:
                            self.assertLessEqual(ambiguity(group.values()),2)
                    self.assertEqual(sorted(seen),r['replies'])
                self.assertEqual((count,total),(cert['count'],cert['total']))
                self.assertEqual(count,2 if label=='EMR' else 0)

    def test_lower_bound(self):
        # Even with exact final disclosure, determine all allowed first cuts
        # and both possible decoder actions for each first observation.
        cat=('D','BC','CD')
        for x in cat:
            ys=[y for y in cat if y!=x]
            possible={}
            for i in sorted({i if u==x else j for t in self.tables.values() for u,v,i,j in t if x in (u,v)}):
                data={y:grouped(self.tables,x,i,y) for y in ys}
                bad={y:{s for v in rows.values() for s,t in v.items()
                        if sum(len(b)>1 for b in t)>2} for y,rows in data.items()}
                valid=[(c,a,b) for c in range(81) for a,b in product(ys,repeat=2)
                       if not any(0 in sides(s,c) for s in bad[a])
                       and not any(1 in sides(s,c) for s in bad[b])]
                possible[i]=valid
                if x!='BC':
                    continue
                bounds=[]
                for c,a,b in valid:
                    total=0
                    required=[]
                    for bit,y in enumerate((a,b)):
                        for j,table in data[y].items():
                            group={s:t for s,t in table.items() if bit in sides(s,c)}
                            if not group:
                                continue
                            total+=1
                            if ambiguity(group.values())>2:
                                safe=[k for k in range(81) if all(ambiguity([t for s,t in group.items()
                                      if h in sides(s,k)])<=2 for h in (0,1))]
                                required.append((bit,j,safe))
                    bounds.append((len(required),total))
                    if i==0:
                        self.assertEqual(required,[(0,0,list(range(42,61)))])
                    if i==1:
                        self.assertEqual(required,[(1,2,list(range(28,37)))])
                self.assertEqual(min(bounds),{-1:(0,4),0:(1,9),1:(1,9),2:(0,7)}[i])
                if i==2:
                    self.assertEqual(min(total for n,total in bounds),4)
            if x=='BC':
                self.assertEqual(possible[0],[(c,'CD','D') for c in range(28,37)])
                self.assertEqual(possible[1],[(c,'CD','D') for c in range(42,61)])
            else:
                self.assertTrue(any(not v for v in possible.values()))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=HERE.parents[2])
    ROOT=parser.parse_args().root
    unittest.main(argv=['test_limen'])
