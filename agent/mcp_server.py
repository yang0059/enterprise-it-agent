import sys,json
SERVICES={'vpn':'degraded','identity':'healthy','mail':'degraded','storage':'warning','database':'healthy','print':'healthy','security':'healthy','app':'degraded','backup':'warning'}
def handle(m):
    p=m.get('params',{}); method=m['method']
    if method=='initialize':return {'protocolVersion':'2025-03-26','capabilities':{'tools':{}},'serverInfo':{'name':'opsassist-mcp','version':'1.0'}}
    if method=='tools/list':return {'tools':[{'name':'get_service_status','description':'Read synthetic service health','inputSchema':{'type':'object','properties':{'service':{'type':'string','enum':list(SERVICES)}},'required':['service'],'additionalProperties':False}}]}
    if method=='tools/call':
        a=p.get('arguments',{}); s=a.get('service')
        if p.get('name')!='get_service_status' or set(a)!={'service'} or s not in SERVICES:return {'isError':True,'content':[{'type':'text','text':'Invalid input'}]}
        return {'content':[{'type':'text','text':json.dumps({'service':s,'status':SERVICES[s],'environment':'simulation'})}]}
    raise ValueError('Unknown method')
if __name__=='__main__':
    for line in sys.stdin:
        m=json.loads(line)
        if 'id' not in m:continue
        try:r={'result':handle(m)}
        except Exception:r={'error':{'code':-32602,'message':'Invalid request'}}
        print(json.dumps({'jsonrpc':'2.0','id':m['id'],**r}),flush=True)
