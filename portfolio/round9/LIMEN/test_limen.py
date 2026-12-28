"""Independent replay of feasible branches and prices."""
import argparse
import csv
import importlib.util
import unittest
from fractions import Fraction as F
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]


def read(name):
    with (HERE/name).open() as f:
        return list(csv.DictReader(f))


def reply(value,delta):
    matches=[i for i in range(-1,6) if delta+i*100<=value<=delta+(i+1)*100]
    assert len(matches)==1
    return matches[0]


def simulate(s,name):
    delta,b,c,d=(int(s[k]) for k in ('delta','B','C','D'))
    assert 0<=b<=100 and 0<=c<=200 and 50<=d<=300
    i=reply(b+c,delta)
    if i==-1:
        return 0,0
    if i==0:
        return 1,int(delta>=40 and reply(c+d,delta)==0)
    if i==1:
        return 1,int(delta<60 and reply(d,delta)==2)
    assert i==2
    if name=='29':
        return 1,0
    if name=='26CD':
        return 0,int(reply(c+d,delta)==3)
    return 0,int(reply(d,delta)==1)


class TestCosts(unittest.TestCase):
    def test_support(self):
        data=read('states.csv')
        self.assertEqual(len(data),120)
        self.assertEqual(len({tuple(s[k] for k in ('delta','B','C','D')) for s in data}),120)
        extra=read('witnesses.csv')
        for s in data+extra:
            self.assertEqual(simulate(s,'26CD')==simulate(s,'26D'),s in data)
        prices=read('prices.csv')
        for r in prices:
            a=F(r['a_over_b'])
            name=r['policy']
            def cost(s,p):
                x,y=simulate(s,p)
                return a*x+y
            total=F()
            for s in data:
                if int(s['i'])!=2:
                    weight=F(1,120)
                else:
                    favored=simulate(s,'26D')[1]
                    w={'uniform':(1,1),'D_up':(1,4),'D_down':(4,1)}[r['scenario']]
                    weight=F(w[favored],12*(6*w[0]+4*w[1]))
                self.assertEqual(weight,F(s[r['scenario']]))
                total+=weight*cost(s,name)
            self.assertEqual(total,F(r['mean']))
            self.assertEqual(max(cost(s,name) for s in data+extra),F(r['worst']))
            self.assertEqual(max(cost(s,name)-min(cost(s,p) for p in ('29','26D','26CD'))
                                 for s in data+extra),F(r['max_regret']))
            self.assertEqual(int(r['optimal']),int(total==min(F(t['mean']) for t in prices
                if (r['scenario'],r['a_over_b'])==(t['scenario'],t['a_over_b']))))

    def test_continuous(self):
        spec=importlib.util.spec_from_file_location('reference',ROOT/'portfolio/round8/LIMEN/test_limen.py')
        old=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(old)
        old.ROOT=ROOT
        old.TestBits.setUpClass()
        old.TestBits('test_lower_bound').test_lower_bound()
        tables=old.TestBits.tables
        for y,trigger in [('D',1),('CD',3)]:
            grouped=old.grouped(tables,'BC',2,y)
            self.assertEqual(len(grouped),4)
            self.assertEqual([j for j,t in grouped.items() if old.ambiguity(t.values())>2],[trigger])
            for t in grouped.values():
                for bit in (0,1):
                    self.assertLessEqual(old.ambiguity([v for s,v in t.items()
                                                       if bit in old.sides(s,32)]),2)
        opts=read('options.csv')
        self.assertEqual(len(opts),676)
        for r in opts:
            if r['i']=='2':
                k=int(r['first_cut'])
                feasible={b for s in tables for b in old.sides(s,k)}
                if len(feasible)==2:
                    self.assertEqual(r['representative'],'29')
                else:
                    self.assertEqual(r['representative'],'26'+r['one' if 1 in feasible else 'zero'])


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=HERE.parents[2])
    ROOT=parser.parse_args().root
    unittest.main(argv=['test_limen'])
