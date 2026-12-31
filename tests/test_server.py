import http.client
import json
from http.server import ThreadingHTTPServer
import threading
import unittest
from unittest.mock import patch

from app.server import Handler


class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join()

    def request(self,method,path,body=None,headers=None):
        connection=http.client.HTTPConnection('127.0.0.1',self.server.server_port,timeout=3)
        connection.request(method,path,body=body,headers=headers or {})
        response=connection.getresponse();status=response.status;data=response.read()
        connection.close()
        return status,data

    def test_ui_and_library(self):
        status,body=self.request('GET','/')
        self.assertEqual(status,200);self.assertIn(b'My South Indian Plate',body)
        status,body=self.request('GET','/api/recipes')
        self.assertEqual(len(json.loads(body)['recipes']),5)
        self.assertNotIn('source_unit_ingredient_mass_g',body.decode())

    def test_json_validation(self):
        self.assertEqual(self.request('POST','/api/compare','{bad')[0],400)
        self.assertEqual(self.request('POST','/api/compare','[]')[0],400)

    def test_origin_and_host_restrictions(self):
        self.assertEqual(self.request('POST','/api/compare','{}',{'Origin':'https://other.example'})[0],403)
        self.assertEqual(self.request('GET','/',headers={'Host':'other.example'})[0],403)

    def test_compare_response(self):
        payload={'meal_a':[{'recipe_id':'ASC144','source_units':1}],
                 'meal_b':[{'recipe_id':'ASC144','source_units':2}], 'source_units_confirmed':True}
        status,body=self.request('POST','/api/compare',json.dumps(payload))
        self.assertEqual(status,200)
        self.assertEqual(json.loads(body)['action'],'compare_source_estimates')

    def test_status_never_returns_secret_values(self):
        from app.settings import Settings
        with patch('app.server.Settings.load',return_value=Settings(fireworks_key='private-fireworks',langsmith_key='private-langsmith')):
            status,body=self.request('GET','/api/status')
        self.assertEqual(status,200)
        self.assertNotIn(b'private-fireworks',body);self.assertNotIn(b'private-langsmith',body)
        self.assertTrue(json.loads(body)['fireworks_configured'])

    def test_browser_cannot_enable_full_content_traces(self):
        status,_=self.request('POST','/api/agent',json.dumps({'capture_content':True,'question':'test'}))
        self.assertEqual(status,400)

    def test_agent_endpoint_does_not_pass_private_trace_controls(self):
        with patch('app.agent.run_agent',return_value={'action':'clarify'}) as agent:
            status,_=self.request('POST','/api/agent',json.dumps({'question':'test'}))
        self.assertEqual(status,200)
        self.assertEqual(agent.call_args.kwargs,{})

    def test_review_page_and_empty_ledger(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as d,patch('app.reviews.REVIEW_DIR',Path(d)):
            self.assertEqual(self.request('GET','/review')[0],200)
            status,body=self.request('GET','/api/review')
            self.assertEqual(status,200)
            self.assertEqual(json.loads(body)['summary']['reviewed'],0)
            self.assertEqual(self.request('POST','/api/review','{}')[0],400)
