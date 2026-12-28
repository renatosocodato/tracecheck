"""Floyd-Warshall replay and direct enumeration of second-query mappings."""
import argparse
import csv
import importlib.util
import json
import unittest
from itertools import combinations, product
from pathlib import Path

HERE=Path(__file__).resolve().parent


def exhaustive_roots(table):
    # For each possible initial window, enumerate every map i -> next window.
    roots={}
    for x in {w for key in table for w in key[:2]}:
        entries=[]
        for (u,v,i,j),bits in table.items():
            m=sum(len(s)>1 for s in bits)
            if u==x:
                entries.append((i,v,m))
            if v==x:
                entries.append((j,u,m))
        labels=sorted({i for i,y,m in entries})
        options=sorted({y for i,y,m in entries})
        costs=[]
        for actions in product(options,repeat=len(labels)):
            policy=dict(zip(labels,actions))
            costs.append(max(m for i,y,m in entries if policy[i]==y))
        roots[x]=min(costs)
    return roots


class TestTiming(unittest.TestCase):
    def test_timing(self):
        spec=importlib.util.spec_from_file_location('offline',ROOT/'portfolio/round5/LIMEN/test_limen.py')
        other=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(other)
        cert=json.loads((HERE/'policies.json').read_text())
        tables={n:[other.direct(n,i) for i in range(80)] for n in (3,4)}
        for n in tables:
            for i,t in enumerate(tables[n]):
                self.assertEqual(exhaustive_roots(t),cert[str(n)][i]['roots'])
        zones={'E':range(18,28),'M':range(36,42),'R':range(60,70)}
        with (HERE/'regions.csv').open() as stream:
            for row in csv.DictReader(stream):
                n=int(row['gaps'])
                name=row['region']
                idx={'all':range(80),'gain':range(40,60),'0.25+0.80':[20,64]}.get(name)
                if idx is None:
                    idx=[i for z in name for i in zones[z]]
                data=[tables[n][i] for i in idx]
                l,h,_,_=other.exhaustive(data)
                self.assertEqual(l+h,tuple(int(row[k]) for k in ('late_F','late_A','hidden_F','hidden_A')))
        # Check the coarsened policy using only the zone, including final decisions.
        for z,indices in zones.items():
            data=[tables[4][i] for i in indices]
            _,_,texts,_=other.exhaustive(data)
            costs=[]
            for (x,y,i,j),s in texts.items():
                if x=='D':
                    second='CD' if (z,i) in [('M',0),('R',1)] else 'BC'
                    if second==y:
                        costs.append(s.count('?'))
            self.assertEqual(max(costs),2)
        for i,j in combinations((20,40,64),2):
            _,_,texts,_=other.exhaustive([tables[4][i],tables[4][j]])
            for x in ('D','BC'):
                for y in {'D','BC','CD'}-{x}:
                    worst=max(s.count('?') for (u,v,a,b),s in texts.items()
                              if (u==x and a==0 and v==y) or (v==x and b==0 and u==y))
                    self.assertEqual(worst,3)
        with (HERE/'replay.csv').open() as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),12800)
        for r in rows:
            n,i,j=map(int,(r['gaps'],r['first'],r['last']))
            idx=range(i,j+1) if r['kind']=='intervals' else (i,j)
            vals=[cert[str(n)][t] for t in idx]
            for field,key in [('between_A','roots'),('between_no_index','pairs')]:
                for k in range(6):
                    good=[]
                    for v in vals:
                        good.append({x for name,m in v[key].items() if m<=k for x in name.split('+')})
                    if set.intersection(*good):
                        break
                self.assertEqual(k,int(r[field]))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=HERE.parents[2])
    ROOT=parser.parse_args().root
    unittest.main(argv=['test_limen'])
