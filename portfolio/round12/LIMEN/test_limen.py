"""Cross-check by prefix distances and direct enumeration of threshold tuples."""
import argparse
import csv
import importlib.util
import time
import unittest
from itertools import combinations
from math import comb
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]


def read(file):
    with file.open() as f:
        return list(csv.DictReader(f))


def physical_case(n,d,k,phi,z,ts):
    return dict(times=' '.join(map(str,[(n-1)*d*k+k-n-z,z]+[1]*n)),
                nodes=' '.join(map(str,[0,0,0]+[2*(i%2) for i in range(1,n+1)])),
                Q=d*k,phi=phi,ts=' '.join(map(str,ts)))


def solve(tables,N,cat):
    rows=[{} for _ in range(N)]
    for table in tables:
        for key,bits in table.items():
            x,y,i,j=key
            if x not in cat or y not in cat:
                continue
            for w,v,p in ((x,y,i),(y,x,j)):
                row=rows[w].setdefault(p,{}).setdefault(v,{})
                row[key]=tuple(a|b for a,b in zip(row.get(key,bits),bits))
    return {x:max(min(max(sum(len(s)>1 for s in t) for t in values.values())
                      for values in row.values()) for row in rows[x].values()) for x in cat}


class Independent(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder=ROOT/'portfolio/round11/LIMEN'
        spec=importlib.util.spec_from_file_location('reference',cls.folder/'test_limen.py')
        cls.ref=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.ref)

    def test_examples(self):
        old=read(self.folder/'instances.csv')
        output=read(HERE/'policies.csv')
        self.assertEqual(len(output),87)
        for pos,row in enumerate(output):
            n,d,k=map(int,(row['n'],row['d'],row['k']))
            if pos<len(old):
                g=old[pos]
            else:
                g=physical_case(n,d,k,n+1,n+2,[n+1]+[2*n+3+i*(d*k+1) for i in range(n)])
            N=n+2
            data=[self.ref.physical(g,s) for s in range(-4,5)]
            known=[solve([t],N,range(N)) for t in data]
            hidden=solve(data,N,range(N))
            self.assertEqual((max(v[0] for v in known),hidden[0],
                              max(min(v.values()) for v in known),min(hidden.values())),
                             tuple(int(row[x]) for x in ('X_known','X_hidden','free_known','free_hidden')))
            if pos>=len(old):
                self.assertEqual((int(row['free_known']),int(row['free_hidden'])),(1,2))
                for drop in range(N):
                    cat=set(range(N))-{drop}
                    worst=max(min(solve([t],N,cat).values()) for t in data)
                    self.assertEqual(worst,int(row['removed_known'].split()[drop]))

    def test_search(self):
        # A leaf of cost >=2 contains at least one adjacent threshold pair.
        # Enumerate candidate tuples one by one. The two endpoints alone
        # suffice to rule them out if each tuple fails on at least one.
        total=0
        for row in read(HERE/'search.csv'):
            n,k,phi,z=map(int,(row['n'],row['k'],row['phi'],row['Z']))
            N=n+2
            values=range(n+1,n*k+1)
            g=physical_case(n,1,k,phi,z,values)
            probes=[]
            for s in (-4,4):
                data=self.ref.physical(g,s)
                fail={}
                for (x,y,i,j),bits in data.items():
                    mask=sum(1<<index for index,b in enumerate(bits) if len(b)>1)
                    if mask.bit_count()<2:
                        continue
                    for a,b,p in ((x,y,i),(y,x,j)):
                        fail.setdefault(a,{}).setdefault(p,{}).setdefault(b,set()).add(mask)
                # A root fails if some first answer defeats every continuation.
                probes.append([[list(options.values()) for options in fail.get(x,{}).values()
                                if len(options)==N-1] for x in range(N)])
            count=0
            for ts in combinations(range(len(values)),N):
                mask=sum(1<<t for t in ts)
                for roots in probes:
                    for rows in roots:
                        for options in rows:
                            for leaves in options:
                                if not any((mask&leaf).bit_count()>=2 for leaf in leaves):
                                    break
                            else:
                                break
                        else:
                            break
                    else:
                        break
                else:
                    self.fail((n,k,phi,z,ts))
                count+=1
            self.assertEqual(count,comb(n*k-n,N))
            self.assertEqual(int(row['free_known']),0)
            total+=count
        self.assertEqual(total,925314)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=HERE.parents[2])
    ROOT=parser.parse_args().root
    start=time.process_time()
    result=unittest.main(argv=['test_limen'],exit=False).result
    print('CPU',time.process_time()-start)
    raise SystemExit(not result.wasSuccessful())
