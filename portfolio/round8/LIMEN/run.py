"""Minimize requests for one final ordered bit at a fixed minimax target."""
import argparse
import csv
import importlib.util
import json
import time
from functools import lru_cache
from itertools import product
from pathlib import Path

HERE=Path(__file__).resolve().parent
ALL=(1<<81)-1
Z={'E':range(18,28),'M':range(36,42),'R':range(60,70)}


def module(repo,n):
    spec=importlib.util.spec_from_file_location('base',repo/f'round{n}/LIMEN/run.py')
    m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def split(k):
    # Stratum 2j is a point, 2j+1 an open interval. An interior cut
    # duplicates the stratum's truth patterns on either side.
    return ((1<<80)-(1<<k),(1<<(k+k%2))-1)


def ids(mask):
    return [k for k in range(81) if mask>>k&1]


def solve(parts,active,cat,target):
    # Per transcript, store the origins allowing each truth value.
    data={}
    for s in active:
        for (x,y,i,j),bits in parts[s].items():
            for a,b,u,v in ((x,y,i,j),(y,x,j,i)):
                windows=data.setdefault(a,{}).setdefault(u,{}).setdefault(b,{})
                masks=windows.setdefault(v,[0]*10)
                for k in range(10):
                    if bits>>k&1:
                        masks[k]|=1<<s

    @lru_cache(None)
    def leaf(masks,group):
        def cost(g):
            return sum(bool(masks[k]&g) and bool(masks[k+5]&g) for k in range(5))
        if not (masks[0]|masks[5])&group:
            return None
        if cost(group)<=target:
            return False,ALL
        ok=sum(1<<k for k in range(81) if all(cost(g&group)<=target for g in split(k)))
        return True,ok

    def options(row,group):
        for y,windows in row.items():
            allowed=ALL
            requests={}
            replies=[]
            for j,masks in sorted(windows.items()):
                r=leaf(tuple(masks),group)
                if r is None:
                    continue
                need,safe=r
                if not safe:
                    break
                replies.append(j)
                if need:
                    requests[j]=safe
                    allowed &= safe
            else:
                yield y,allowed,requests,replies

    results={}
    for x,rows in data.items():
        by_index={}
        for i,row in sorted(rows.items()):
            policies=[]
            for k in range(81):
                for pair in product(*(options(row,g) for g in split(k))):
                    count=sum(len(r) for y,m,r,j in pair)
                    total=sum(len(j) for y,m,r,j in pair)
                    policies.append((count,total,k,pair))
            by_index[i]=policies
        results[x]=by_index
    return results


def optimize(pool,mode,cut=None,first=None):
    candidates=[]
    for x,rows in pool.items():
        chosen={}
        for i,policies in rows.items():
            def legal(p):
                _,_,k,pair=p
                if first is not None and k!=first:
                    return False
                a,b=(o[1] for o in pair)
                if mode=='fixed':
                    return (a&b)>>cut&1
                if mode=='index':
                    return a&b
                if mode=='history':
                    return a and b
                return True
            best=min((p for p in policies if legal(p)),key=lambda p:p[:3],default=None)
            if best is None:
                break
            chosen[i]=best
        else:
            candidates.append((sum(p[0] for p in chosen.values()),
                               sum(p[1] for p in chosen.values()),x,chosen))
    return min(candidates,key=lambda v:v[:3],default=None)


def export(result,mode,cut):
    if result is None:
        return None
    count,total,x,chosen=result
    out=[]
    for i,(_,_,k,pair) in chosen.items():
        for bit,(y,common,requests,replies) in enumerate(pair):
            if not replies:
                continue
            final={}
            for j,m in requests.items():
                if mode=='index':
                    m=pair[0][1]&pair[1][1]
                if mode=='history':
                    m=common
                final[j]=cut if mode=='fixed' else ids(m)[len(ids(m))//2]
            out.append(dict(i=i,first_cut=k,bit=bit,second=y,replies=replies,final=final))
    return dict(count=count,total=total,first=x,rules=out)


def write(name,rows):
    with (HERE/name).open('w',newline='',encoding='utf8') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main(root):
    start=time.process_time()
    repo=root/'portfolio'
    base=module(repo,4)
    old=module(repo,5)
    case=json.loads((repo/'round3/LIMEN/certificates.json').read_text())[1]
    models=base.build(case)
    ts=[round(t*480) for t in case['thresholds']]
    parts={s:old.point(base,models,ts,6*s) for z in Z.values() for s in z}
    with (repo/'round7/LIMEN/results.csv').open() as f:
        prior={r['region']:r for r in csv.DictReader(f) if r['exact_final']=='1'}
    summary,profiles,certs=[],[],{}
    proof=[]
    for label in ('E','M','R','EM','ER','MR','EMR'):
        active=[s for z in label for s in Z[z]]
        pool=solve(parts,active,case['catalog'],2)
        if label=='EMR':
            for i,policies in pool['BC'].items():
                for count,total,k,pair in policies:
                    requests=[(bit,j,ids(m)) for bit,(_,_,leaves,_) in enumerate(pair)
                              for j,m in leaves.items()]
                    assert len(requests)<=1
                    bit,j,valid=requests[0] if requests else ('','',[])
                    proof.append(dict(i=i,first_cut=k,zero=pair[0][0],one=pair[1][0],
                                      total=total,count=count,bit=bit,j=j,
                                      safe_cuts=' '.join(map(str,valid))))
        fixed_first=any(optimize(pool,'leaf',first=k) for k in range(81))
        assert fixed_first==(int(prior[label]['global_cut'])==2)
        certs[label]={}
        for mode in ('fixed','index','history','leaf'):
            attempts=[]
            for cut in (range(81) if mode=='fixed' else [None]):
                result=optimize(pool,mode,cut)
                if mode=='fixed':
                    profiles.append(dict(region=label,cut=cut,requests=result[0] if result else ''))
                if result:
                    attempts.append((result,cut))
            if attempts:
                result,cut=min(attempts,key=lambda t:t[0][:3])
                certs[label][mode]=export(result,mode,cut)
                count,total,x,_=result
            else:
                count=total=x=''
            summary.append(dict(region=label,second_cut=mode,global_first_feasible=int(fixed_first),
                                undecided=2 if attempts else 3,requests=count,branches=total,first=x))
    write('branches.csv',proof)
    write('results.csv',summary)
    write('fixed.csv',profiles)
    (HERE/'policies.json').write_text(json.dumps(certs,indent=2)+'\n')
    print('CPU',time.process_time()-start)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=HERE.parents[2])
    main(parser.parse_args().root)
