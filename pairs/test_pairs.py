from design import panels, jobs, items, M, Counter, read, HERE
from score import score, corrected, controls
import json

def test_contrasts():
    ps=panels()
    assert ps[0]['durations']==[34,30,30]
    rows=list(items(ps))
    data={k:(text,order) for k,text,order in jobs(ps)}
    for arm in 'AB':
        counts=Counter()
        for r in rows:
            uid=r['uid']
            t,m=data[uid+'/'+arm]
            assert uid not in t and len(r['value'])==2
            assert int(r['value']) not in r['trace']['time']
            counts[r['lang'],r['mode'],m.index(r['gold'])]+=1
            a,ma=data[uid+'/A'];b,mb=data[uid+'/B']
            assert ma[4:]+ma[:4]==mb
            assert a.split('A. ')[0]==b.split('A. ')[0]
            assert a.split('<|im_end|>')[1:]==b.split('<|im_end|>')[1:]
        assert len(counts)==48 and set(counts.values())=={4}
        for r,s in zip(rows[::2],rows[1::2]):
            t,m=data[r['uid']+'/'+arm]
            u,n=data[s['uid']+'/'+arm]
            assert m==n and t.replace('"claimed seconds": "'+r['value']+'"','"claimed seconds": "'+s['value']+'"')==u

def test_scoring():
    rows=list(items(panels()))
    result=score(rows,[corrected(r,r['mode']) for r in rows])
    assert (result['pairs'],result['triples'],result['joint'])==(96,32,192)
    assert result['rule_switch']==dict(yes_yes=32,no_no=32,change=128)
    for m in M:
        result=score(rows,[controls(r)['oracle_exec_'+m] for r in rows])
        assert result['triples']==0 and result['pairs']==(52 if m=='span' else 54)
    result=score(rows,['unsupported defer']*192)
    assert result['defers']==192 and result['pairs']==result['joint']==0

def test_recorded_answers():
    # Recount with unordered pairs keyed by family, rule and language.
    ps=panels();results=read(HERE/'scores.json')
    for name in ('small','large'):
        events={e['key']:e for e in map(json.loads,(HERE/(name+'.jsonl')).read_text().splitlines())}
        options={k:m for k,_,m in jobs(ps)}
        for arm in 'AB':
            hits=Counter()
            for r in items(ps):
                k=r['uid']+'/'+arm
                selected=max(zip(options[k],events[k]['scores']),key=lambda t:t[1])[0]
                if selected==r['gold']:hits[r['family'],r['lang'],r['mode']]+=1
            actual=results['methods'][name+arm]
            assert actual['pairs']==sum(n==2 for n in hits.values())
            assert actual['joint']==sum(hits.values())

def test_posthoc_shortcut():
    """Design limitation found after locking. No access to a second claim."""
    def shortcut(trace,mode,seconds):
        t,x=trace['time'],trace['signal']
        a,b=trace['band']
        inside=[i for i,v in enumerate(x) if a<=v<=b]
        i,j=inside[0],inside[-1]
        assert i>0 and inside==list(range(i,j+1))
        exits=j<len(t)-1
        extends=(a<x[i]<b) or (exits and a<x[j]<b)
        takes_low={'span':True,'hold':not exits,'linear':not extends}[mode]
        return takes_low==(seconds==t[j]-t[i])
    rows=list(items(panels()))
    for r in rows:
        accept=shortcut(r['trace'],r['mode'],int(r['value']))
        assert accept==r['gold'].endswith(' supported')
    assert shortcut(rows[0]['trace'],'hold',31)  # false positive outside the two-value design
