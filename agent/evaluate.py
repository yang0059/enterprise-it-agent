import json,tempfile
from pathlib import Path
from . import core
ROOT=Path(__file__).resolve().parent.parent
def evaluate():
    cases=json.loads((ROOT/'agent/cases.json').read_text(encoding='utf-8'));out={}
    with tempfile.TemporaryDirectory() as d:
        old=core.DB;core.DB=Path(d)/'eval.db'
        try:
            for v in ('v1','v2'):
                rows=[]
                for c in cases:
                    s=core.start(c['q'],v);actual=(s['source'] or {}).get('id')
                    rows.append({'question':c['q'],'expected_source':c['id'],'actual_source':actual,'answer':s['answer'],'correct':actual==c['id'] and c['phrase'].lower() in s['answer'].lower()})
                n=sum(r['correct'] for r in rows);out[v]={'correct':n,'total':len(rows),'accuracy':n/len(rows),'cases':rows}
        finally:core.DB=old
    return out
if __name__=='__main__':
    r=evaluate();(ROOT/'docs/evidence/evaluation.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
    for v,a in r.items():print(f"{v}: {a['correct']}/{a['total']} = {a['accuracy']:.0%}")
