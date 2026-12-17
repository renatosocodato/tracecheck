"""Dense evidence retrieval. Reads no test answers."""
import os, json, time, random
from pathlib import Path
import numpy as np
from tracecheck.router import MODES
from studies.freeze import digest,dump,sha,save
from retrieval.fetch import FILES

CUTS=[0,.02,.05,.1,.15,.2,.3,.4,.5,.75,1,100]
def load(path):return json.loads(Path(path).read_text())
def norm(X):
    return X/np.maximum(np.linalg.norm(X,axis=-1,keepdims=True),1e-12)

class Embed:
    def __init__(self,dir):
        os.environ['TOKENIZERS_PARALLELISM']='false'
        import onnxruntime as ort
        from tokenizers import Tokenizer
        for f,h in FILES.items():assert sha(dir/Path(f).name)==h
        self.tok=Tokenizer.from_file(str(dir/'tokenizer.json'))
        opt=ort.SessionOptions()
        opt.intra_op_num_threads=1
        opt.inter_op_num_threads=1
        opt.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
        self.s=ort.InferenceSession(str(dir/'model.onnx'),sess_options=opt,providers=['CPUExecutionProvider'])
    def __call__(self,text):
        tokens=self.tok.encode('query: '+text)
        if len(tokens.ids)>512:raise ValueError('Input too long.')
        feeds={'input_ids':tokens.ids,'attention_mask':tokens.attention_mask,'token_type_ids':tokens.type_ids}
        inputs={x.name:np.array([feeds[x.name]],dtype=np.int64) for x in self.s.get_inputs()}
        out=self.s.run(None,inputs)[0]
        if out.shape!=(1,len(tokens.ids),384) or not np.isfinite(out).all():raise ValueError(out.shape)
        pooling=np.average(out[0].astype('float64'),axis=0,weights=tokens.attention_mask)
        return norm(pooling)

def ridge(x,y,q):
    mu=x.mean(axis=0)
    z=norm(x-mu)
    alpha=np.linalg.solve(z@z.T+.3*np.eye(len(z)),np.eye(5)[y])
    return norm(q-mu) @ z.T @ alpha

def recommend(scores):
    ordered=np.sort(scores,axis=1)
    return scores.argmax(axis=1),ordered[:,-1]-ordered[:,-2]

def cv(x,y,groups):
    pred=np.zeros((len(y),5))
    for group in np.unique(groups):
        held=(groups==group)
        pred[held]=ridge(x[~held],y[~held],x[held])
    p,gap=recommend(pred)
    grid=[]
    for cut in CUTS:
        take=(p<3)&(gap>=cut)
        grid.append(dict(cut=cut,accepted=int(take.sum()),wrong=int((take&(p!=y)).sum())))
    chosen=next(g['cut'] for g in grid if not g['wrong'])
    return chosen,grid,pred

def train(cal,test,labels,X,Q):
    y=np.array([MODES.index(labels[c['id']]['mode']) for c in cal])
    f=np.array([labels[c['id']]['family'] for c in cal])
    cutoff,grid,oof=cv(X,y,f)
    scores=ridge(X,y,Q)
    pred,margin=recommend(scores)
    sims=Q@X.T
    results={}
    for i,c in enumerate(test):
        key=c['id']
        rng=random.Random(20261216+int(key,16))
        nearest={};control={}
        for j,k in enumerate(MODES):
            pos=int(np.argmax(np.where(y==j,sims[i],-np.inf)))
            a=cal[pos]['id']
            nearest[k]=a
            pool=[r['id'] for r in cal if labels[r['id']]['mode']==k and labels[r['id']]['language']==labels[a]['language']]
            control[k]=rng.choice(pool)
        results[key]=dict(label=MODES[pred[i]],gap=float(margin[i]),scores=scores[i].tolist(),
                          accepted=bool(pred[i]<3 and margin[i]>=cutoff),
                          neighbour=MODES[y[sims[i].argmax()]],nearest=nearest,control=control,
                          rotation=int(digest(key),16)%5)
    return dict(cut=cutoff,grid=grid,oof=oof.tolist(),cases=results)

def main():
    meta=load('retrieval/commit.json')
    for f,h in meta['files'].items():assert sha(f)==h
    primary=load('studies/commit.json')
    cal=load('studies/cal.json');test=load('studies/test.json');labels=load('studies/cal_key.json')
    assert all(digest(v)==primary['inputs'][k] for k,v in [('cal',cal),('test',test)])
    assert digest(labels)==primary['answers']['cal']
    model=Embed(Path(os.environ['TMPDIR'])/'tracecheck-e5')
    t=time.time()
    vectors=np.array([model(c['text']) for c in cal+test])
    elapsed=time.time()-t
    assert np.isfinite(vectors).all() and np.allclose(np.linalg.norm(vectors,axis=1),1)
    X=vectors[:len(cal)];Q=vectors[len(cal):]
    data=train(cal,test,labels,X,Q)
    with open('retrieval/vectors.npy','xb') as f:np.save(f,vectors,allow_pickle=False)
    save('retrieval/routes.json',dict(**data,elapsed=elapsed,sha=sha('retrieval/vectors.npy')))
    print('Embedded',len(vectors),elapsed)
if __name__=='__main__':main()
