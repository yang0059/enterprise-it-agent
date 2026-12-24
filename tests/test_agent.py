import unittest,tempfile,subprocess,sys,os,json
from pathlib import Path
from unittest.mock import patch
from agent import core
from agent.evaluate import evaluate
from agent.mcp_client import service_status
class TestAgent(unittest.TestCase):
    def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.old=core.DB;core.DB=Path(self.tmp.name)/'test.db'
    def tearDown(self):core.DB=self.old;self.tmp.cleanup()
    def test_rag(self):self.assertIn('[KB-01]',core.start('VPN timeout')['answer'])
    def test_mcp(self):self.assertEqual(service_status('vpn')['status'],'degraded')
    def test_approval(self):
        s=core.start('VPN timeout create ticket');self.assertIsNone(s['ticket']);self.assertEqual(s['status'],'awaiting_approval');a=core.run(s['id'],decision=True);self.assertIsNotNone(a['ticket']);self.assertEqual(a,core.run(s['id'],decision=True))
    def test_denial(self):
        s=core.start('VPN timeout create ticket');self.assertIsNone(core.run(s['id'],decision=False)['ticket'])
    def test_forbidden(self):self.assertEqual(core.start('VPN restart')['status'],'denied')
    def test_unknown(self):self.assertIsNone(core.start('量子香蕉')['source'])
    def test_resume(self):
        s=core.start('VPN timeout',pause_after=1)
        r=json.loads(subprocess.check_output([sys.executable,'-c',f'from agent.core import run;import json;print(json.dumps(run({s["id"]!r})))'],env={**os.environ,'AGENT_DB':str(core.DB)},text=True));self.assertEqual(r['trace'][0],s['trace'][0]);self.assertEqual(r['status'],'completed')
    def test_limit(self):
        s=core.start('VPN timeout',pause_after=1)
        with patch.object(core,'MAX_STEPS',1):self.assertEqual(core.run(s['id'])['status'],'failed')
    def test_evaluation(self):
        r=evaluate();self.assertEqual(r['v1']['correct'],8);self.assertEqual(r['v2']['correct'],10)
    def test_invalid(self):
        with self.assertRaises(ValueError):core.start('')
