"""Irregular thresholds. All coordinates in integer ticks of 1/(8m) s."""
import csv
from pathlib import Path
from bisect import bisect_right

HERE=Path(__file__).resolve().parent


def design(m):
    l=m//2
    r=m-l
    P=4*2**(r-1)
    N=P-2
    U=8*m
    def side(n):
        return [(P//2**(n-i)-1)*U+2*i for i in range(1,n+1)]
    left,right=side(l),side(r)
    T=left[-1]+right[-1]+(N+1)*U+2
    ts=left+[T-v for v in reversed(right)]
    A=N*U+3*U//2
    C=N*U+U//2
    B=T-A-C
    phases=[2*i+1 for i in range(1,l+1)]+[U//2+2*(m-i)+1 for i in range(r,0,-1)]
    private=[v//U for v in left[:-1]]+[N,N+1]+[2*N+1-v//U for v in reversed(right[:-1])]
    return U,A,B,C,ts,phases,private


def cut_costs(m):
    U,A,B,C,ts,phases,private=design(m)
    W=A+C
    chosen=[]
    matrix=[]
    for i in range(-1,W//U+1):
        p=i*U
        active=[(s,t) for s,t in zip(ts,ts[1:]) if max(p,0)<s and t<=min(W,p+U)+B]
        def good(o):
            for s,t in active:
                low=min(s,s-p+C)
                high=t-min(A,p+U)
                if low+(o-low)%U>=high:
                    return False
            return True
        options=[j for j,o in enumerate(phases) if good(o)]
        assert options,(m,i,ts,phases)
        if i in private:
            assert options==[private.index(i)],(m,i,options,private)
            matrix.append([m,i,options[0]+1,' '.join('1' if j in options else '0' for j in range(m))])
        chosen.append(options[0])
    assert len(set(chosen))==m
    return matrix


def direct(m):
    # Enumerate all second readings, with no cut criterion.
    U,A,B,C,ts,phases,private=design(m)
    W=A+C
    roots=[{} for _ in range(m+1)]
    def emit(i,j,p,q,lo,hi):
        risk=bisect_right(ts,hi)-bisect_right(ts,lo)
        for x,y,k in ((i,j,p),(j,i,q)):
            row=roots[x].setdefault(k,{})
            row[y]=max(row.get(y,0),risk)
    for j,o in enumerate(phases,1):
        for p in range(-U,W+1,U):
            for q in range(o-U,B+C+1,U):
                low=max(0,p-A,q-B)
                high=min(C,p+U,q+U)
                if low<=high:
                    emit(0,j,p,q,max(low,p,q,p+q-high),
                         min(high+A+B,p+U+B,q+U+A,p+q+2*U-low))
        for k in range(1,j):
            # Two shifted readings of the same residual variable.
            for q in range(o-U,B+C+1,U):
                start=q-(q-phases[k-1])%U
                for z in (start-U,start,start+U):
                    lo,hi=max(q,z,0),min(q+U,z+U,B+C)
                    if lo<=hi:
                        emit(j,k,q,z,lo,hi+A)
    def score(omit):
        return [max(min(v for y,v in row.items() if y!=omit) for row in rows.values())
                for x,rows in enumerate(roots) if x!=omit]
    for x,rows in enumerate(roots):
        for k,r in rows.items():
            assert len(r)==m,(x,k,r,U,A,B,C,phases)
    full=score(None)
    drops=[min(score(j)) for j in range(m+1)]
    fixed=min(max(r[y] for r in rows.values()) for x,rows in enumerate(roots)
              for y in range(x+1,m+1))
    assert full[0]==1 and min(full[1:])>=2 and min(drops)>=2 and fixed>=2
    for j,i in enumerate(private,1):
        assert [y for y,v in roots[0][i*U].items() if v<=1]==[j]
    return [m,U,A,B,C,' '.join(map(str,ts)),' '.join(map(str,phases)),fixed,min(full),
            ' '.join(map(str,full)),' '.join(map(str,drops))]


def write(name,header,rows):
    with (HERE/name).open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(header.split())
        out.writerows(rows)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    write('private.csv','m index unique_y feasible', (row for m in range(2,21) for row in cut_costs(m)))
    write('direct.csv','m unit A B C thresholds phases fixed adaptive roots removed',
          (direct(m) for m in range(2,13)))
