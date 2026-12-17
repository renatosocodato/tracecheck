"""Small offline kernel ridge text classifier, independent of the two LLMs."""
from collections import Counter
import math,re,unicodedata

def words(text):
    text=unicodedata.normalize("NFD",text.lower())
    return re.findall("[a-z0-9]+", "".join(c for c in text if unicodedata.category(c)!="Mn"))

def features(text):
    tokens=words(text)
    result=Counter()
    for token in tokens:
        result["w:"+token]+=1
        word="^"+token+"$"
        for size in (3,4,5):
            for i in range(len(word)-size+1):
                result["c:"+word[i:i+size]]+=1
    for a,b in zip(tokens,tokens[1:]):
        result["b:"+a+" "+b]+=1
    return result

def vector(text,idf):
    freq=features(text)
    weighted={k:(1+math.log(n))*idf[k] for k,n in freq.items() if k in idf}
    norm=math.sqrt(sum(v*v for v in weighted.values()))
    return {k:v/norm for k,v in weighted.items()}

def recommend(text,model):
    if not isinstance(text,str) or len(text)>800:raise ValueError("Text limit is 800 characters.")
    terms=vector(text,model['idf'])
    scores=[sum(v*model['weights'][k][j] for k,v in terms.items()) for j in range(len(model['classes']))]
    order=sorted(range(len(scores)),key=lambda i:-scores[i])
    gap=scores[order[0]]-scores[order[1]]
    return dict(label=model['classes'][order[0]] if terms else 'unknown',
                gap=gap,scores=scores,overlap=len(terms))
