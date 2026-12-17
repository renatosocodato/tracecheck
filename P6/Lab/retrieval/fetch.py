"""Download only pinned public data files. No third-party model Python is loaded."""
from pathlib import Path
import subprocess,sys
from studies.weights import sha
REV='761b726dd34fb83930e26aab4e9ac3899aa1fa78'
FILES={'tokenizer.json':'0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39',
       'onnx/model.onnx':'4aa845c27760e06e9a686b9d8b5d440eae4b6612cd09e5b522b716d3941f77ff'}
if __name__=='__main__':
    dest=Path(sys.argv[1])
    dest.mkdir(exist_ok=True,mode=0o700)
    for name,value in FILES.items():
        path=dest/Path(name).name
        if not path.exists():
            subprocess.run(['curl','-fsSL','--max-time','360','--retry','2','-o',str(path),'https://huggingface.co/Xenova/multilingual-e5-small/resolve/'+REV+'/'+name],check=True)
        if sha(path)!=value:raise ValueError(name)
        print(name,'verified',flush=True)
