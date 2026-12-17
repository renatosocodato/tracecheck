"""Public GGUF shards. Nothing from this workstation is sent to the model host."""
from pathlib import Path
import hashlib, subprocess, sys
REV='bb5d59e06d9551d752d08b292a50eb208b07ab1f'
FILES={
'qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf':'dfce12e3862a5283ccfb88221b48480e58745165de856439950d0f22590580db',
'qwen2.5-7b-instruct-q4_k_m-00002-of-00002.gguf':'539cf93f78e887edea1c04e2d7d8cdaca9d01dae9c9025bcb8accbe29df3d72a'}
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
if __name__=='__main__':
    dest=Path(sys.argv[1])
    dest.mkdir(exist_ok=True,mode=0o700)
    for name,value in FILES.items():
        path=dest/name
        if not path.exists():
            part=path.with_suffix('.partial')
            subprocess.run(['curl','-fsSL','--retry','2','--connect-timeout','20','--max-time','900','-C','-','-o',str(part),'https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GGUF/resolve/'+REV+'/'+name],check=True)
            if sha(part)!=value:raise ValueError(name)
            part.rename(path)
        elif sha(path)!=value:raise ValueError(name)
        print(name,'verified',flush=True)
