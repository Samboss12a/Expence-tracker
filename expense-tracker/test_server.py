import copy
import json
import tempfile
import unittest
import sys
from types import SimpleNamespace
import threading
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen
from pathlib import Path
from unittest.mock import patch
import server

class TrackerTests(unittest.TestCase):
    def test_chat_sends_summary_without_transaction_descriptions(self):
        data = copy.deepcopy(server.DEFAULT)
        data['transactions'] = [{'id':'x','type':'expense','amount':500,'date':'2026-12-01','category':'Food','description':'private description'}]
        def create(**payload):
            self.assertEqual(payload['model'], 'sensenova-6.8-flash-lite')
            self.assertNotIn('private description', json.dumps(payload))
            self.assertIn('"Food": 500', payload['messages'][1]['content'])
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content='Try planning meals.'))])
        def client(**kwargs):
            self.assertEqual(kwargs['base_url'], 'https://token.sensenova.ai/v1')
            self.assertEqual(kwargs['api_key'], 'test-key')
            return SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
        fake_module = SimpleNamespace(OpenAI=client, APIError=Exception)
        with tempfile.TemporaryDirectory() as directory, patch.object(server, 'DATA', Path(directory)/'data.json'), patch.object(server, 'DATABASE', Path(directory)/'test.sqlite3'), patch.dict(server.os.environ, {'SENSENOVA_API_KEY':'test-key'}), patch.dict(sys.modules, {'openai':fake_module}):
            server.DATA.write_text(json.dumps(data), encoding='utf-8')
            httpd = ThreadingHTTPServer(('127.0.0.1', 0), server.Handler)
            thread = threading.Thread(target=httpd.serve_forever, daemon=True); thread.start()
            try:
                body=json.dumps({'month':'2026-12','messages':[{'role':'user','content':'How can I save?'}]}).encode()
                req=Request('http://127.0.0.1:%s/api/chat' % httpd.server_port, data=body, headers={'Content-Type':'application/json','Origin':'http://127.0.0.1:8765'})
                with urlopen(req, timeout=5) as response:
                    self.assertEqual(json.load(response)['reply'], 'Try planning meals.')
            finally:
                httpd.shutdown(); httpd.server_close(); thread.join()

    def test_validation_and_totals(self):
        data = copy.deepcopy(server.DEFAULT)
        data['transactions'] = [
            {'id':'a','type':'income','amount':10000,'date':'2026-12-01','category':'Salary','description':''},
            {'id':'b','type':'expense','amount':1234,'date':'2026-12-02','category':'Food','description':'Lunch'},
            {'id':'c','type':'expense','amount':300,'date':'2026-11-02','category':'Food','description':''},
        ]
        self.assertTrue(server.validate(data))
        self.assertEqual(server.totals(data['transactions'], '2026-12'), {'income':10000,'expense':1234,'categories':{'Food':1234}})
        data['transactions'][0]['date']='2026-02-30'
        self.assertFalse(server.validate(data))

    def test_save_and_invalid_import(self):
        with tempfile.TemporaryDirectory() as directory:
            target=Path(directory)/'data.json'
            with patch.object(server, 'DATA', target), patch.object(server, 'DATABASE', Path(directory)/'test.sqlite3'):
                server.save(copy.deepcopy(server.DEFAULT))
                before=server.load()
                with self.assertRaises(ValueError): server.save({'version':1})
                self.assertEqual(server.load(),before)
                self.assertTrue(server.validate(before))

    def test_migration_and_profile_persist(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(server, 'DATA', Path(directory)/'data.json'), patch.object(server, 'DATABASE', Path(directory)/'test.sqlite3'):
            original = copy.deepcopy(server.DEFAULT)
            original['budgets']['2026-12'] = 5000
            server.DATA.write_text(json.dumps(original), encoding='utf-8')
            data = server.load()
            self.assertEqual(data, original)
            data['profile'] = {'name':'Alex', 'age':30, 'gender':'Nonbinary'}
            server.save(data)
            self.assertEqual(server.load(), data)
            self.assertEqual(json.loads(server.DATA.read_text(encoding='utf-8')), original)
            data['profile']['age'] = 150
            with self.assertRaises(ValueError): server.save(data)
            self.assertEqual(server.load()['profile']['age'], 30)

if __name__ == '__main__': unittest.main()
