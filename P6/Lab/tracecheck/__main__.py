"""tracecheck verify, replay, bounds, suggest, route, batch."""
import argparse,csv,json,sys
from pathlib import Path
from .exact import loads,certify,replay,InputError,Trace
from .bounds import speed_report
from .advice import suggest,advise

def batch(source):
    """JSONL supports one independent case per line, including explicit failures."""
    with open(source) as stream:
        for i,line in enumerate(stream,1):
            try:
                yield {'line':i,'ok':True,'certificate':certify(loads(line))}
            except (ValueError,TypeError,ArithmeticError,RecursionError) as e:
                yield {'line':i,'ok':False,'error':str(e)}

def main():
    parser=argparse.ArgumentParser(prog='tracecheck',description='Verify sampled-signal residence claims locally.')
    sub=parser.add_subparsers(dest='operation',required=True)
    for name in ('verify','replay','bounds','suggest','route','batch'):
        p=sub.add_parser(name)
        p.add_argument('file',type=Path)
        if name=='bounds':p.add_argument('--rate',required=True,help='Maximum amplitude change per trace time unit')
        if name=='route':p.add_argument('--weights',type=Path,required=True,help='Trusted Qwen2.5 Instruct GGUF file')
    args=parser.parse_args()
    op=args.operation
    def output(o):print(json.dumps(o,ensure_ascii=False,allow_nan=False,sort_keys=True))
    try:
        if op=='batch':
            bad=False
            for report in batch(args.file):
                output(report)
                bad |= not report['ok']
            return 2 if bad else 0
        if args.file.stat().st_size>1048576:raise InputError('File exceeds 1 MiB.')
        obj=loads(args.file.read_text(encoding='utf8'))
        if op=='verify':
            output(certify(obj))
        elif op=='replay':
            ok=replay(obj)
            output(dict(matches=ok))
            return 0 if ok else 1
        else:
            if type(obj) is not dict:raise InputError('Expected JSON object.')
            if op=='bounds':
                if obj.get('amplitude_error',0) not in (0,'0'):
                    raise InputError('Rate bounds require exact readings. Remove amplitude error first.')
                output(speed_report(obj['trace'],args.rate))
            else:
                text=obj['instruction']
                if not isinstance(text,str) or not text.strip():raise InputError('Provide an instruction.')
                report=suggest(text) if op=='suggest' else advise(text,args.weights)
                output(dict(advisory=True,requires_confirmation=True,report=report))
    except (OSError,ValueError,ArithmeticError,KeyError,TypeError,RecursionError,ImportError,RuntimeError) as e:
        print(json.dumps(dict(error=str(e))),file=sys.stderr)
        return 2
    return 0
if __name__=='__main__':raise SystemExit(main())
