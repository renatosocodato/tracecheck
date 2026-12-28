"""Four-threshold catalogue. Integer ticks of 1/N seconds."""
import csv
import importlib.util
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
from string import ascii_uppercase

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('sensor', HERE.parents[1]/'round4/LIMEN/run.py')
sensor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sensor)
PHASES = (1, 8, 6, 12)


def direct(n):
    a, c, b, d = n+6, n+2, n+15, n+1
    cells = [[(i, f+i*n) for i in range(-1, (width-f)//n+1)]
             for f,width in zip((4,*PHASES), (a+c, *([b+c]*4)))]
    for x,y in combinations(range(5),2):
        for (i,p),(j,q) in product(cells[x],cells[y]):
            if x == 0:
                lo,hi = max(0,p-a,q-b),min(c,p+n,q+n)
                if lo > hi:
                    continue
                left = max(lo,p,q,p+q-hi)
                right = min(hi+a+b,p+n+b,q+n+a,p+q+2*n-lo)+d
            else:
                left = max(0,p,q)
                top = min(b+c,p+n,q+n)
                if left > top:
                    continue
                right = top+a+d
            yield x,y,i,j,left,right


def physical(n):
    sensor.S = n
    lengths = [1]*10+[n+7,n+3,n+16]+[1]*13+[n+2]
    assert sum(lengths) == 4*n+51
    names = [ascii_uppercase[:12]]+[ascii_uppercase[11:13+14-f] for f in PHASES]
    case = dict(times=[Fraction(t,n) for t in lengths],
                nodes=[3+Fraction(1,n)]*28,catalog=names)
    for x,y,i,j,lo,hi in sensor.leaves(sensor.build(case),16):
        yield names.index(x),names.index(y),i,j,lo-27,hi-27


def check(n):
    leaves = list(direct(n))
    assert sorted(leaves)==sorted(physical(n))
    ts = (1,n+8,3*n+14,4*n+23)
    matrix = {}
    for x,y,i,j,l,h in leaves:
        if x==0:
            matrix[i,y]=max(matrix.get((i,y),0),sum(l<t<=h for t in ts))
    rows = [[matrix[i,j] for j in range(1,5)] for i in range(-1,3)]
    assert rows==[[2-int(i==j) for j in range(4)] for i in range(4)],rows
    named = [(str(x),str(y),*rest) for x,y,*rest in leaves]
    fixed,adaptive,root = sensor.score(named,ts)
    drops = [sensor.score([r for r in named if str(w) not in r[:2]],ts)[1] for w in range(5)]
    assert (fixed,adaptive,root)==(2,1,'0') and min(drops)>=2,(drops,root)
    return [n,Fraction(4*n+51,n),len(leaves),fixed,adaptive,*drops,
            *[' '.join(map(str,row)) for row in rows]]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    rows=[check(n) for n in (32,33,40,64,100,1000,10000,1000000)]
    with (HERE/'physical.csv').open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow('N H leaves fixed adaptive drop_X drop_1 drop_8 drop_6 drop_12 first left right last'.split())
        out.writerows(rows)
