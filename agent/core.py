import os,sqlite3,json,uuid,datetime,re
from pathlib import Path
from contextlib import contextmanager
from .rag import STORE
from .mcp_client import service_status
MAX_STEPS=5
DB=Path(os.getenv('AGENT_DB',str(Path(__file__).resolve().parent.parent/'data/state.db')))
FORBIDDEN=re.compile(r'\b(restart|reboot|reset service|delete|purge|disable|failover)\b|重啟|重新啟動|刪除|停用',re.I)
TICKET=re.compile(r'\b(create ticket|open ticket)\b|建立工單',re.I)
@contextmanager
def connect():
    DB.parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(DB,timeout=10)
    try:
        with c:
            c.execute('CREATE TABLE IF NOT EXISTS tasks(id TEXT PRIMARY KEY,state TEXT NOT NULL)')
            yield c
    finally:c.close()
def save(c,s):c.execute('INSERT INTO tasks VALUES (?,?) ON CONFLICT(id) DO UPDATE SET state=excluded.state',(s['id'],json.dumps(s,ensure_ascii=False)))
def load(c,task):
    r=c.execute('SELECT state FROM tasks WHERE id=?',(task,)).fetchone()
    if not r:raise KeyError('Task not found')
    return json.loads(r[0])
def get(task):
    with connect() as c:return load(c,task)
def trace(s,tool,detail):s['trace'].append({'step':len(s['trace'])+1,'tool':tool,'detail':detail,'time':datetime.datetime.now(datetime.timezone.utc).isoformat()})
def start(q,version='v2',pause_after=None):
    if not isinstance(q,str) or not q.strip() or len(q)>1000:raise ValueError('Question must contain 1–1000 characters')
    if version not in ('v1','v2'):raise ValueError('Invalid version')
    s={'id':uuid.uuid4().hex,'question':q,'version':version,'phase':'retrieve','status':'running','trace':[],'source':None,'health':None,'answer':'','ticket':None}
    with connect() as c:save(c,s)
    return run(s['id'],pause_after=pause_after)
def run(task,decision=None,pause_after=None):
    steps=0
    while True:
        with connect() as c:
            c.execute('BEGIN IMMEDIATE');s=load(c,task)
            if s['status'] in ('completed','denied','failed'):return s
            if s['phase']=='approval' and decision is None:return s
            if len(s['trace'])>=MAX_STEPS:
                s.update(status='failed',phase='done',answer='Step limit reached');save(c,s);return s
            if s['phase']=='retrieve':
                d=STORE.search(s['question'],s['version']);s['source']=d
                trace(s,'search_kb',{'source':d['id'] if d else None,'score':d['score'] if d else 0});s['phase']='status' if d else 'answer'
            elif s['phase']=='status':
                try:s['health']=service_status(s['source']['service']);trace(s,'MCP:get_service_status',s['health'])
                except Exception as e:trace(s,'MCP:get_service_status',{'error':type(e).__name__})
                s['phase']='answer'
            elif s['phase']=='answer':
                d=s['source'];s['answer']=d['text']+' ['+d['id']+']' if d else 'No sufficiently relevant runbook found. Escalate to help desk.'
                if s['health']:s['answer']+=' | Simulated health: '+s['health']['status']
                if FORBIDDEN.search(s['question']):
                    trace(s,'policy',{'decision':'deny','reason':'Unsupported high-risk operation'});s.update(status='denied',phase='done')
                elif TICKET.search(s['question']) and d:
                    trace(s,'policy',{'decision':'human approval required'});s.update(status='awaiting_approval',phase='approval')
                elif TICKET.search(s['question']):
                    trace(s,'policy',{'decision':'deny','reason':'No grounded service'});s.update(status='denied',phase='done')
                else:trace(s,'answer',{'source':d['id'] if d else None});s.update(status='completed',phase='done')
            elif s['phase']=='approval':
                if decision is True:
                    s['ticket']={'id':'SIM-'+s['id'][:8].upper(),'service':s['source']['service'],'environment':'simulation'}
                    trace(s,'create_simulated_ticket',s['ticket']);s.update(status='completed',phase='done')
                else:trace(s,'policy',{'approved':False});s.update(status='denied',phase='done')
            save(c,s)
        steps+=1
        if s['status']!='running' or (pause_after and steps>=pause_after):return s
