"""Recompute the cells by shortest paths and enumerate two-action bit decoders."""
import argparse
import csv
import importlib.util
import json
import unittest
from itertools import product
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]


def strata(n,name):
    if name=='all':
        return range(80)
    if n==3:
        return range(40,60)
    if name=='0.25+0.80':
        return [20,64]
    return [s for s in range(80) if any(lo<=s<hi for z,lo,hi in
            [('E',18,28),('M',36,42),('R',60,70)] if z in name)]


def branch(data,x,indices,final):
    # For each possible first reading, group by second window and reply.
    grouped={}
    for s in indices:
        for (u,v,i,j),truth in data[s].items():
            if v==x:
                u,v,i,j=v,u,j,i
            if u==x:
                grouped.setdefault((i,v,j),[]).append((s,truth))
    costs={}
    for (i,y,j),items in grouped.items():
        if final:
            m=max(sum(len(b)>1 for b in truth) for s,truth in items)
        else:
            m=sum(len(set.union(*(set(t[k]) for s,t in items)))>1 for k in range(5))
        costs[i,y]=max(costs.get((i,y),0),m)
    return costs


class OrderedBit(unittest.TestCase):
    def test_decoders(self):
        spec=importlib.util.spec_from_file_location('reference',ROOT/'portfolio/round5/LIMEN/test_limen.py')
        ref=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ref)
        tables={n:[ref.direct(n,s) for s in range(80)] for n in (3,4)}
        certificates=json.loads((HERE/'policies.json').read_text())
        with (HERE/'results.csv').open() as f:
            results=list(csv.DictReader(f))
        self.assertEqual(len(results),22)
        for cert,result in zip(certificates,results):
            n,region,final=cert['gaps'],cert['region'],cert['exact_final']
            active=strata(n,region)
            best_global=best_local=5
            for x,root in cert['roots'].items():
                ys=[y for y in ref.CASES[n][2] if y!=x]
                rows={i:[] for i,y in branch(tables[n],x,active,final)}
                cache={}
                def side(ids):
                    if ids not in cache:
                        cache[ids]=branch(tables[n],x,ids,final)
                    return cache[ids]
                for cut in range(81):
                    # Stratum s has scaled infimum s-(s%2), supremum s+(s%2).
                    one=side(tuple(s for s in active if s-s%2<cut))
                    zero=side(tuple(s for s in active if s+s%2>cut or s==cut))
                    for i in rows:
                        costs=[max(one.get((i,a),0),zero.get((i,b),0))
                               for a,b in product(ys,repeat=2)]
                        rows[i].append(min(costs))
                        rule=root['policy'][str(i)]
                        if cut==rule['cut']:
                            for name,data in [('one',one),('zero',zero)]:
                                if any((i,y) in data for y in ys):
                                    self.assertLessEqual(data[i,rule[name]],root['conditional'])
                curve=list(map(max,zip(*rows.values())))
                self.assertEqual(curve,root['global_cost'])
                optimum=max(map(min,rows.values()))
                self.assertEqual(optimum,root['conditional'])
                for i,values in rows.items():
                    rule=root['policy'][str(i)]
                    self.assertEqual([k for k,m in enumerate(values) if m<=optimum],
                                     list(range(rule['first_cut'],rule['last_cut']+1)))
                best_global=min(best_global,min(curve))
                best_local=min(best_local,optimum)
            self.assertEqual((best_global,best_local),(int(result['global_cut']),int(result['index_cut'])))
            if region=='EMR':
                self.assertEqual((best_global,best_local),(3,2 if final else 3))
                if final:
                    p=cert['roots']['BC']['policy']
                    self.assertEqual([(p[i]['first_cut'],p[i]['last_cut']) for i in ('0','1')],
                                     [(28,36),(42,60)])


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=ROOT)
    ROOT=parser.parse_args().root
    unittest.main(argv=['test_limen'])
