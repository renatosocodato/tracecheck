"""One local, human-confirmed review. No access to held-out answers."""
import argparse,json,os,sys,html
from pathlib import Path
import numpy as np
from tracecheck.advice import suggest
from tracecheck.exact import loads,certify,METHODS
from tracecheck.router import MODES
from studies.lexicon import lexicon
from studies.freeze import digest,sha
from retrieval.compat import embed

def review(obj,weights):
    result=certify(obj)
    text=obj['instruction']
    root=Path(__file__).resolve().parents[1]
    cal=embed.load(root/'studies/cal.json')
    labels=embed.load(root/'studies/cal_key.json')
    meta=embed.load(root/'studies/commit.json')
    if digest(cal)!=meta['inputs']['cal'] or digest(labels)!=meta['answers']['cal']:
        raise ValueError('Calibration mismatch.')
    vectors=root/'retrieval/vectors.npy'
    if sha(vectors)!=(root/'retrieval/vectors.sha256').read_text().split()[0]:
        raise ValueError('Calibration vector mismatch.')
    x=np.load(vectors,allow_pickle=False)[:len(cal)]
    y=np.array([MODES.index(labels[v['id']]['mode']) for v in cal])
    query=embed.Embed(weights)(text)
    probs=embed.ridge(x,y,query[None,:])[0]
    idx=int(probs.argmax())
    candidates=np.where(y==idx,x@query,-np.inf)
    nearest=cal[int(candidates.argmax())]
    portable=suggest(text)
    votes={'rules':lexicon(text),'portable':portable['label'],'E5':MODES[idx]}
    agreed=len(set(votes.values()))==1
    chosen=obj['method']
    mismatch=any(v!=chosen for v in votes.values())
    return dict(instruction=text,advisory=votes,agreement=agreed,
                review_required=mismatch or chosen not in METHODS,nearest_in_E5_class=nearest,
                note='The certificate is conditional on the explicit input method. Agreement does not validate its meaning.',
                certificate=result)

def render(r):
    esc=lambda z:html.escape(str(z))
    v=r['certificate']['result']
    rows=''.join('<tr><th>'+esc(k)+'</th><td>'+esc(s['duration'])+' '+esc(v['unit'])+'</td><td>'+esc(s['verdict'])+'</td><td>'+esc(', '.join(a+' to '+b for _,a,b in s['evidence']) or 'none')+'</td></tr>' for k,s in v['alternatives'].items())
    votes=''.join('<li>'+esc(k)+' · '+esc(a)+'</li>' for k,a in r['advisory'].items())
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>TraceCheck · Local review</title>
<style>body{{margin:6vw auto;max-width:880px;padding:20px;color:#153b43;font:17px/1.5 system-ui}}small,h2{{color:#00695c}}blockquote{{font:24px/1.35 Georgia;border-left:3px solid #00695c;padding-left:17px;margin-left:0}}table{{border-collapse:collapse;width:100%}}td,th{{text-align:left;border-bottom:1px solid #ccc;padding:9px;overflow-wrap:anywhere}}pre{{white-space:pre-wrap;overflow-wrap:anywhere;font-size:12px}}strong{{color:#9e451d}}</style>
<small>RENATO SOCODATO · TRACECHECK LAB</small>
<h1>Review of a duration claim</h1><blockquote>{esc(r['instruction'])}</blockquote>
<p><strong>{'Check the measurement convention before relying on this result.' if r['review_required'] else 'All three suggestions match the supplied convention.'}</strong></p>
<p>The input specifies {esc(v['method'])}. Under that choice the claim of {esc(v['value'])} ± {esc(v['tolerance'])} {esc(v['unit'])} receives the verdict <b>{esc(v['verdict'])}</b>.</p>
<h2>Numerical evidence</h2><table><tr><th>Rule</th><th>Duration</th><th>Verdict</th><th>Intervals</th></tr>{rows}</table>
<h2>Advisory readings</h2><ul>{votes}</ul><p>Closest calibration example within the E5 choice</p><blockquote>{esc(r['nearest_in_E5_class']['text'])}</blockquote>
<p>{esc(r['note'])}</p><details><summary>Reproducible certificate</summary><pre>{esc(json.dumps(r['certificate'],indent=2,ensure_ascii=False))}</pre></details></html>"""

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('file',type=Path)
    args.add_argument('--weights',type=Path,required=True)
    args.add_argument('--html',action='store_true')
    a=args.parse_args()
    try:
        r=review(loads(a.file.read_text()),a.weights)
        print(render(r) if a.html else json.dumps(r,ensure_ascii=False))
    except (ValueError,KeyError,OSError) as exc:
        sys.exit('Review unavailable. '+str(exc))
