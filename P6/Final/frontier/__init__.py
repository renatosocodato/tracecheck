"""Finite conventions and continuous trajectory bounds are distinct questions."""
from tracecheck.exact import METHODS,verify

def classify(votes):
    states=set(votes)
    if not states or not states<={'supported','contradicted','unresolved'}:
        raise ValueError('Declare at least one valid result')
    if {'supported','contradicted'}<=states:return 'assumption-dependent'
    if 'unresolved' in states:return 'unresolved'
    return 'all-'+next(iter(states))

def identify(record,modes=METHODS):
    modes=tuple(modes)
    if not modes or len(set(modes))!=len(modes) or not set(modes)<=set(METHODS):
        raise ValueError('Invalid convention set')
    r=verify(record)
    if record['method']=='unsupported':raise ValueError('Outside scope')
    alternatives={m:r['alternatives'][m] for m in modes}
    return dict(declared=list(modes),original=r['verdict'],scope='declared conventions only',
                decision=classify(z['verdict'] for z in alternatives.values()),alternatives=alternatives)
