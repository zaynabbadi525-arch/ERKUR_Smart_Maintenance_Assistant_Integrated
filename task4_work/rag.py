"""Frequency Bag-of-Words retrieval with raw dot-product scoring."""
import csv, re
from collections import Counter

STOPWORDS = set("a an the is are was were be to of in on at for and or if it this that with as by from then than do does what how when which should can i my we you".split())

def stem(token):
    for suffix in ("ing", "ed", "es", "s"):
        if len(token) > len(suffix) + 3 and token.endswith(suffix):
            return token[:-len(suffix)]
    return token

def tokenize(text):
    return [stem(t) for t in re.findall(r"[a-z0-9]+", str(text).lower()) if t not in STOPWORDS]

def load_chunks(path):
    """Load standard chunk CSV or the structured ERKUR text chunk file."""
    if path.lower().endswith('.txt'):
        raw = open(path, encoding='utf-8-sig').read()
        blocks = re.findall(r'\[CHUNK_ID:\s*(.*?)\](.*?)(?=\[CHUNK_ID:|\Z)', raw, flags=re.S)
        chunks = []
        for cid, body in blocks:
            def field(name):
                m = re.search(rf'^\[{name}:\s*(.*?)\]\s*$', body, flags=re.M)
                return m.group(1).strip() if m else ''
            content = re.search(r'\[CONTENT\]\s*(.*?)(?=\[IMPORTANT_NOTE\]|\Z)', body, flags=re.S)
            text = content.group(1).strip() if content else body.strip()
            chunks.append({'id':cid.strip(), 'source':field('SOURCE_ID') or 'ERKUR reference',
                           'section':field('TOPIC'), 'title':field('TITLE'),
                           'keywords':field('KEYWORDS'), 'failure_code':'',
                           'text':text, 'provenance':field('PROVENANCE'),
                           'status':field('STATUS'), 'machine':field('MACHINE')})
        if not chunks:
            raise ValueError('No structured chunks found in ERKUR text file')
        return chunks
    with open(path, newline='', encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    chunks=[]
    for i,row in enumerate(rows):
        body=(row.get('text') or row.get('content') or '').strip()
        if not body: continue
        chunks.append({'id':row.get('chunk_id',str(i)), 'source':row.get('source','unknown'),
                       'section':row.get('section',''), 'title':row.get('title',''),
                       'keywords':row.get('keywords',''), 'failure_code':row.get('failure_code',''),
                       'text':body, 'provenance':row.get('provenance',''),
                       'status':row.get('status',''), 'machine':row.get('machine','')})
    if not chunks: raise ValueError('No non-empty chunks found')
    return chunks

class BowRetriever:
    def __init__(self,chunks):
        self.chunks=chunks
        self.vocab=sorted({t for c in chunks for t in tokenize(self._doc(c))})
        self.index={t:i for i,t in enumerate(self.vocab)}
        self.vectors=[self._vec(self._doc(c)) for c in chunks]
        self.norms=[sum(x*x for x in v)**0.5 for v in self.vectors]
    @staticmethod
    def _doc(c): return f"{c.get('title','')} {c.get('keywords','')} {c.get('text','')}"
    def _vec(self,text):
        v=[0]*len(self.vocab)
        for token,count in Counter(tokenize(text)).items():
            if token in self.index: v[self.index[token]]=count
        return v
    def search(self,query,k=4,min_score=1):
        q=self._vec(query); qn=sum(x*x for x in q)**0.5
        if not qn:return []
        scored=[]
        for i,v in enumerate(self.vectors):
            raw=sum(a*b for a,b in zip(q,v))
            if raw>0:
                cosine=raw/(qn*self.norms[i]) if self.norms[i] else 0
                scored.append((raw,cosine,i))
        scored.sort(key=lambda x:(x[0],x[1]),reverse=True)
        out=[]
        for raw,cos,i in scored:
            if raw<min_score:continue
            c=self.chunks[i]
            out.append({'score':raw,'cosine_score':round(cos,4),'id':c['id'],'source':c['source'],
                        'section':c['section'],'title':c['title'],'failure_code':c.get('failure_code',''),
                        'provenance':c.get('provenance',''),'status':c.get('status',''),
                        'snippet':c['text'][:700]})
            if len(out)>=k:break
        return out
