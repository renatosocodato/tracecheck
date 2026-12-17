"""Public measurement example with original sequence identity and frame units."""
import csv,hashlib,subprocess,sys,json,tempfile,os
from pathlib import Path
from collections import defaultdict, Counter
from fractions import Fraction as Q
from tracecheck.exact import verify, Trace, measure, METHODS
from tracecheck.bounds import minimum_speed,bounds
from studies.freeze import dump
from studies.weights import sha
REV='4b1211cadd1fb3af34a1ec3e21f62383ffd9e368'
def rows():
    groups=defaultdict(list)
    for r in csv.DictReader(open('examples/mlci.csv')):
        groups[r['cell_id']].append(r)
    for ident,points in groups.items():
        assert len({p['replicate'] for p in points})==1
        assert ident.startswith(points[0]['replicate'].split('7260137_')[-1])
        yield ident,points

def prepare():
    data=[];examples=[]
    for name,points in rows():
        meta=dict(track=name,sequence=points[0]['replicate'],n=len(points))
        if len(points)<2:
            data.append(dict(meta,status='single_observation'))
            continue
        obj=dict(time=[p['time'] for p in points],signal=[p['signal'] for p in points],band=['13','14.5'],unit='frame')
        tr=Trace.read(obj)
        assert all(b-a==20 for a,b in zip(tr.time,tr.time[1:]))
        values=[measure(tr,k)[0] for k in METHODS]
        record=dict(trace=obj,method='ambiguous',instruction='Report total residence in the closed intensity band.',
                    claim=dict(value=str(values[0]),unit='frame'))
        result=verify(record)
        assert result['verdict']=='clarify'
        v=minimum_speed(tr)
        lo,hi=bounds(tr,2*v)
        data.append(dict(meta,status='measured',hold=str(values[0]),span=str(values[1]),linear=str(values[2]),
                         exit_gap=str(values[0]-values[1]),min_rate=str(v),lower_2x=str(lo[0]),upper_2x=str(hi[0])))
        examples.append(dict(name=name,record=record))
    return data,examples

def external():
    # Only for a local checkout. Neither the CLI nor offline reader requires it.
    repo=os.environ.get('RHODYN',Path.home()/'rhodyn')
    def raw(p):
        return subprocess.check_output(['git','-C',repo,'show',REV+':'+p])
    assert raw('examples/mlci_public_intensity_trajectory.csv')==Path('examples/mlci.csv').read_bytes()
    with tempfile.TemporaryDirectory() as d:
        sub=Path(d)/'rhodyn';sub.mkdir()
        (sub/'__init__.py').touch()
        for module in ('schema.py','residence.py'):
            (sub/module).write_bytes(raw('src/rhodyn/'+module))
        code="""
import sys,json
from rhodyn.residence import TrajectoryRecord,ResidenceWindow,score_trace
out={}
for name,rows in json.load(sys.stdin):
    result=score_trace([TrajectoryRecord(name,float(p['time']),'public',float(p['signal'])) for p in rows],ResidenceWindow(13,14.5))
    out[name]=[result.residence_time,sum(s.duration for s in result.segments)]
print(json.dumps(out))
"""
        groups=[(t,r) for t,r in rows() if len(r)>1]
        answer=json.loads(subprocess.check_output([sys.executable,'-E','-S','-c',code],cwd=d,input=dump(groups).encode()))
    return answer

if __name__=='__main__':
    data,examples=prepare()
    complete=[r for r in data if r['status']=='measured']
    if '--external' in sys.argv:
        check=external()
        assert {r['track']:[int(r['hold']),int(r['span'])] for r in complete}==check
        Path('reports/external.json').write_text(dump(dict(commit=REV,source=sha('examples/mlci.csv'),checked=check))+'\n')
    with open('reports/tracks.csv','w') as stream:
        writer=csv.DictWriter(stream,fieldnames=complete[0].keys());writer.writeheader();writer.writerows(data)
    Path('examples/tracks.json').write_text(dump(examples)+'\n')
    print(Counter(r['status'] for r in data),Counter(r['exit_gap'] for r in complete))
    print('unique time estimates per track',Counter(len(set(r[k] for k in METHODS)) for r in complete))
    print('any linear outside pair',[(r['track'],r['hold'],r['span'],r['linear']) for r in complete if Q(r['linear'])>Q(r['hold'])])
