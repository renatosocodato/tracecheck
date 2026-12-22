"""Recompute the continuous extrema on a finer mesh and replay both local cubes."""
import csv
import json
import unittest
from itertools import product
from pathlib import Path

HERE=Path(__file__).resolve().parent


def fine_mesh(case):
    ranges=[range(2*(x+y-6),4*t+1) for x,y,t in
            zip(case['nodes'],case['nodes'][1:],case['times'])]
    table={}
    for p in product(*ranges):
        replies={}
        for w in case['catalog']:
            value=sum(p['ABCD'.index(z)] for z in w)
            replies[w]=[i for i in range(-1,8) if 4*i+2<=value<=4*i+6]
        for x in replies:
            for y in replies:
                if x==y:
                    continue
                for i,j in product(replies[x],replies[y]):
                    table.setdefault((x,y,i,j),set()).add(sum(p)*5)
    return table


def exhaustive(table,cat,targets):
    fixed,adaptive=5,5
    for x in cat:
        rows={}
        for (w,y,i,j),totals in table.items():
            if w!=x:
                continue
            count=sum(len({v>=t for v in totals})==2 for t in targets)
            r=rows.setdefault(i,{})
            r[y]=max(r.get(y,0),count)
        ys=[y for y in cat if y!=x]
        fixed=min(fixed,*(max(r[y] for r in rows.values()) for y in ys))
        adaptive=min(adaptive,min(max(r[y] for r,y in zip(rows.values(),policy))
                                  for policy in product(ys,repeat=len(rows))))
    return fixed,adaptive


class TestGeometry(unittest.TestCase):
    def test_replay(self):
        with (HERE/'replay.csv').open() as f:
            replay=list(csv.DictReader(f))
        for cert in json.loads((HERE/'certificates.json').read_text()):
            table=fine_mesh(cert)
            n=len(cert['times'])
            for x,y,i,j,l,u in cert['branches']:
                values=table[x,y,i,j]
                self.assertEqual((min(values),max(values)),(10*l,10*u))
            self.assertEqual(len(table),2*len(cert['branches']))
            seen=set()
            for row in replay:
                if int(row['gaps'])!=n:
                    continue
                shift=tuple(map(int,row['changes_in_tenths'].split()))
                seen.add(shift)
                ts=[round(20*v)+2*d for v,d in zip(cert['thresholds'],shift)]
                f,a=exhaustive(table,cert['catalog'],ts)
                self.assertEqual((f,a),(int(row['fixed']),int(row['adaptive'])))
                self.assertEqual(f>a,self.local(n,shift))
            self.assertEqual(len(seen),243)

    @staticmethod
    def local(n,shift):
        if n==4:
            return shift[1]<=0 and shift[3]>=0
        return ''.join('+' if s>0 else '-' for s in shift) in {
            '-----','----+','---++','--+++','-++++'}

    def test_continuous_cells(self):
        with (HERE/'regions.csv').open() as f:
            rows=list(csv.DictReader(f))
        for n,count,hits,radius,hit in [(3,8568,110,0,False),(4,6188,25,.05,True)]:
            data=[r for r in rows if int(r['gaps'])==n]
            self.assertEqual(len(data),count)
            self.assertEqual(sum(int(r['gain']) for r in data),hits)
            failed=[r for r in data if not int(r['gain'])]
            self.assertEqual(min(float(r['distance_s']) for r in failed),radius)
            self.assertEqual(any(int(r['attained']) for r in failed
                                 if float(r['distance_s'])==radius),hit)
            for row in data:
                cell=tuple(map(int,row['upper_half_ticks'].split()))
                if n==3 and all(b-a in (0,1) for a,b in zip((1,3,6,9,12),cell)):
                    self.assertEqual(bool(int(row['gain'])), self.local(n,[b-a for a,b in zip((1,3,6,9,12),cell)]))
                if n==4 and cell[0]==3 and cell[1] in (5,6) and cell[2]==8 and cell[3] in (10,11) and cell[4]==13:
                    self.assertEqual(bool(int(row['gain'])),cell[1]==5 and cell[3]==11)


if __name__=='__main__':
    unittest.main()
