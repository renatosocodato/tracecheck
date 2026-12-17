"""Count all attempted retrieval experiments. No comparison across incomplete arms."""
from studies.score import *
from retrieval.worker import prompt as example_prompt
from tracecheck.router import normalize
import fcntl,time

def main():
    folder=Path('retrieval')
    cfg=read(folder/'commit.json')
    routes=read(folder/'routes.json')
    for f,h in cfg['files'].items():assert sha(f)==h
    with open(folder/'run.jsonl') as f:
        fcntl.flock(f,fcntl.LOCK_SH|fcntl.LOCK_NB)
        log=[json.loads(line) for line in f]
    assert time.time()>=cfg['deadline'] or log[-1]['kind']=='closed'
    assert log[0]['routes']==digest(routes) and log[0]['commit']==digest(cfg)
    ex={v['id']:v['text'] for v in read('studies/cal.json')}
    query={v['id']:v['text'] for v in read('studies/test.json')}
    labels=read('studies/test_key.json')
    assert digest(labels)==read('studies/commit.json')['answers']['test']
    requested=set();done={};rows=[]
    for event in log[1:]:
        if event['kind']=='closed':continue
        k=event['id'];size,cid,policy=k.split('.')
        assert cid in cfg['items'] and size in SIZES and policy in ['nearest','control']
        route=routes['cases'][cid]
        if event['kind']=='request':
            assert k not in requested and digest(example_prompt(query[cid],route,ex,policy))==event['prompt']
            requested.add(k)
        else:
            assert k in requested and k not in done
            done[k]=event
            if 'prob' in event:
                by_mode=dict(zip(order_at(route['rotation']),normalize(event['logits'])))
                assert event['prob']==[by_mode[m] for m in MODES]
                choice=winner(event['prob'])
            else:choice='failure'
            rows.append(dict(id=cid,size=size,policy=policy,truth=labels[cid]['mode'],prediction=choice,
                      family=labels[cid]['family'],correct=int(choice==labels[cid]['mode']),
                      tokens=event.get('tokens'),seconds=event.get('seconds')))
    out=dict(attempted=len(requested),unstarted=960-len(requested),valid=sum('prob' in r for r in done.values()))
    for size in SIZES:
        paired_ids=[q for q in cfg['items'] if all('prob' in done.get(f'{size}.{q}.{p}',{}) for p in ['nearest','control'])]
        out[size]={'pairs':len(paired_ids)}
        for p in ['nearest','control']:
            data=[r for r in rows if r['size']==size and r['policy']==p and r['seconds'] is not None]
            out[size][p]=dict(available=len(data),correct_paired=sum(r['correct'] for r in data if r['id'] in paired_ids),
                              tokens=sum(r['tokens'] for r in data),median_s=median(r['seconds'] for r in data) if data else None)
        if len(paired_ids)==240:
            out[size]['delta']=paired([mean(r['correct']*(1 if r['policy']=='nearest' else -1)*2 for r in rows if r['size']==size and r['family']==f) for f in cfg['families']])
    if rows:write_csv('retrieval.csv',rows)
    (DEST/'retrieval.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)
if __name__=='__main__':main()
