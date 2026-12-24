import json, subprocess, sys, os
from pathlib import Path
def service_status(service):
    messages=[{'id':1,'method':'initialize','params':{'protocolVersion':'2025-03-26','capabilities':{},'clientInfo':{'name':'opsassist','version':'1.0'}}},{'method':'notifications/initialized'},{'id':2,'method':'tools/list'},{'id':3,'method':'tools/call','params':{'name':'get_service_status','arguments':{'service':service}}}]
    env={k:v for k,v in os.environ.items() if k in ('PATH','SYSTEMROOT','WINDIR','LANG','LC_ALL')}
    data=''.join(json.dumps({'jsonrpc':'2.0',**m})+'\n' for m in messages)
    proc=subprocess.run([sys.executable,str(Path(__file__).with_name('mcp_server.py'))],input=data,text=True,capture_output=True,timeout=5,check=True,env=env)
    r={m['id']:m['result'] for m in map(json.loads,proc.stdout.splitlines())}
    if r[1]['protocolVersion']!='2025-03-26' or r[3].get('isError'):raise ValueError('MCP rejected')
    return json.loads(r[3]['content'][0]['text'])
