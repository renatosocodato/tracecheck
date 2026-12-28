"""Reconstruct the physical catalogue and test adjacent cells independently."""
import csv
from fractions import Fraction as F
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('sensor',HERE.parents[1]/'round4/LIMEN/run.py')
sensor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sensor)


def physical(n):
    sensor.S=n
    lengths = [1]*8+[n+10,5,n+12]+[1]*5+[2]+[1]*3+[n+1]
    names = ['ABCDEFGHIJ','JKLMNOPQRST','JKLMNOP','JKLM']
    case = dict(times=[F(t,n) for t in lengths],nodes=[3+F(1,n)]*(len(lengths)+1),catalog=names)
    leaves = sensor.leaves(sensor.build(case),12)
    ts = [len(lengths)+t for t in (1,n+5,3*n+9)]
    fixed,adaptive,root = sensor.score(leaves,ts)
    drops = [sensor.score([r for r in leaves if w not in r[:2]],ts)[1] for w in names]
    matrix = {}
    for x,y,i,j,l,h in leaves:
        if x==names[0]:
            key=(i,names.index(y))
            matrix[key]=max(matrix.get(key,0),sum(l<t<=h for t in ts))
    rows = [[matrix[i,j] for j in (1,2,3)] for i in (-1,0,1)]
    assert (fixed,adaptive,root)==(2,1,names[0]) and min(drops)>=2,(rows,drops)
    assert [[v==1 for v in row] for row in rows]==[[i==j for j in range(3)] for i in range(3)]
    return [n,F(sum(lengths),n),fixed,adaptive,*drops,*[' '.join(map(str,row)) for row in rows]]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    rows=[physical(n) for n in (16,20,50,100,1000,10000,1000000)]
    with (HERE/'physical.csv').open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow('N H fixed adaptive drop_X drop_F drop_L drop_R first left right'.split())
        out.writerows(rows)
