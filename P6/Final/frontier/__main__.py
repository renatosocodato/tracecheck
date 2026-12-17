"""Read a single JSON request on stdin. All physical rates use trace time units."""
import json,sys
from . import identify
from .witness import challenge
from .design import design,integrating
from .transfer import cones,decay
from tracecheck.exact import METHODS,digest

def solve(req):
    op=req.get('task')
    if op=='decay':return decay(req['initial'],req['rates'],req['observations'],req['at'])
    if op=='missing':return cones(req['observations'],req['speed'],req['at'])
    if op!='duration':raise ValueError('unknown task')
    c=req['record']
    r=identify(c,req.get('modes',METHODS))
    if r['decision']=='assumption-dependent':
        r['opposing']={v:next(k for k,a in r['alternatives'].items() if a['verdict']==v)
                       for v in ['supported','contradicted']}
    if "sensor" in req:r["integrating"]=integrating(c,req["speed"],**req["sensor"])
    if 'speed' in req:
        r['continuous']=challenge(c,req['speed'])
        r['design']=design(c,req['speed'],req.get('slots'))
    return r
def bundle(req):
    r=solve(req)
    return dict(request=req,result=r,sha256=digest([req,r]))
def replay(b):
    return digest(b)==digest(bundle(b['request']))
if __name__=='__main__':
    from .reader import decode
    try:data=decode(sys.stdin)
    except ValueError as exc:sys.exit(str(exc))
    if sys.argv[1:]==['replay']:
        if not replay(data):sys.exit('Mismatch')
        print('Reproduced')
    elif len(sys.argv)==1:print(json.dumps(bundle(data),indent=2,allow_nan=False))
    else:sys.exit('Usage: python -m frontier [replay]')
