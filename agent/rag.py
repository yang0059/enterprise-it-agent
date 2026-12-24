import json, math, re
from collections import Counter
from pathlib import Path
DOCS=json.loads(Path(__file__).with_name('kb.json').read_text(encoding='utf-8'))
ALIASES={'帳號被鎖住':'account lockout','備份失敗':'backup failure','VPN連不上':'vpn connection failure','密碼重設':'password reset','印表機離線':'printer offline','磁碟空間不足':'disk capacity alert','電子郵件延遲':'email delivery queue','資料庫故障':'database service failure','應用程式延遲':'application latency','惡意程式警報':'endpoint malware security alert'}
def tokens(s): return re.findall(r'[a-z0-9]+',s.lower())
class VectorStore:
    def __init__(self,docs):
        self.docs=docs
        bags=[Counter(tokens((d['title']+' ')*2+d['text'])) for d in docs]
        df=Counter(t for b in bags for t in b)
        self.idf={t:math.log((len(docs)+1)/(n+1))+1 for t,n in df.items()}
        self.vectors=[self.vector(b) for b in bags]
    def vector(self,bag):
        v={t:n*self.idf[t] for t,n in bag.items() if t in self.idf}
        norm=math.sqrt(sum(x*x for x in v.values())) or 1
        return {t:x/norm for t,x in v.items()}
    def search(self,q,version='v2'):
        if version=='v2':
            for a,b in ALIASES.items(): q=q.replace(a,' '+b+' ')
        v=self.vector(Counter(tokens(q)))
        score,i=max((sum(v.get(t,0)*x for t,x in d.items()),i) for i,d in enumerate(self.vectors))
        if score<.15:return None
        return {**self.docs[i],'score':round(score,4),'source':'agent/kb.json#'+self.docs[i]['id']}
STORE=VectorStore(DOCS)
