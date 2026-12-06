"""Verify a conversation survives a cold worker and conflicting writes cannot corrupt it."""
import copy
import json
import os
import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
import api
from session_store import SessionConflict, StoreUnavailable, RedisSessionStore

class FakeSharedStore:
    def __init__(self):self.rows={};self.fail=False
    def read(self,token):
        if self.fail:raise StoreUnavailable('Storage unavailable')
        return copy.deepcopy(self.rows.get(token))
    def create(self,token,data):self.rows[token]=copy.deepcopy(data)
    def save(self,token,expected,data):
        if self.rows[token]['version']!=expected:raise SessionConflict('Please retry')
        self.rows[token]=copy.deepcopy(data)
    def delete(self,token):self.rows.pop(token,None)

class SharedSessionTests(unittest.TestCase):
    def setUp(self):
        self.store=FakeSharedStore()
        self.patch=patch.object(api,'STORE',self.store);self.patch.start()
        self.client=TestClient(api.app)
    def tearDown(self):self.patch.stop()
    def test_cold_start_restores_keys_messages_and_decryption(self):
        state=self.client.post('/api/session?stepwise=true').json()
        for i in range(3):
            api.SESSIONS.clear()
            state=self.client.post('/api/session/advance').json()
        self.assertTrue(state['connected'])
        encrypted=self.client.post('/api/messages',json=dict(algorithm='DES',text='Persist مرحبا',request_id='original')).json()
        worker=TestClient(api.app);worker.cookies.update(self.client.cookies)
        api.SESSIONS.clear()
        restored=worker.get('/api/session').json()
        self.assertEqual(restored['messages'][0]['ct'],encrypted['ct'])
        frame=worker.get(f"/api/messages/{encrypted['id']}/frame?stage=3")
        self.assertEqual(frame.status_code,200,frame.text)
        raw=self.store.rows[self.client.cookies['hind_session']]
        self.assertNotIn('_contexts',raw['messages'][encrypted['id']])
        decrypted=worker.post('/api/messages',json=dict(algorithm='DES',text=encrypted['ct'],operation='decrypt',source_id=encrypted['id'],request_id='inverse'))
        self.assertEqual(decrypted.status_code,200,decrypted.text)
        self.assertEqual(decrypted.json()['result'],'Persist مرحبا')
        self.assertEqual(self.client.get('/api/session').json()['messages'][-1]['result'],'Persist مرحبا')
        worker.delete('/api/session')
        self.assertEqual(self.client.get('/api/session').status_code,401)
    def test_observer_is_shared_between_workers(self):
        self.client.post('/api/session')
        self.client.post('/api/messages',json=dict(algorithm='Vernam',text='PRIVATE SHARED MESSAGE',request_id='private'))
        other=TestClient(api.app);other.cookies.update(self.client.cookies)
        self.client.put('/api/observer',json={'enabled':True})
        response=other.get('/api/session')
        self.assertNotIn('PRIVATE SHARED MESSAGE',response.text)
        self.assertNotIn('shared_key',response.json()['handshake'])
        self.assertEqual(other.post('/api/messages',json=dict(algorithm='DES',text='x',request_id='blocked')).status_code,403)
    def test_missing_storage_in_vercel_fails_explicitly_and_secure_cookie(self):
        with patch.dict(os.environ,{'VERCEL':'1'}):
            created=self.client.post('/api/session')
            self.assertIn('Secure',created.headers['set-cookie'])
            with patch.object(api,'STORE',None):
                self.assertEqual(self.client.post('/api/session').status_code,503)
    def test_storage_failures_and_version_conflicts_are_not_silently_lost(self):
        self.client.post('/api/session')
        self.store.fail=True
        self.assertEqual(self.client.get('/api/session').status_code,503)
        self.store.fail=False
        token=self.client.cookies['hind_session'];old=copy.deepcopy(self.store.rows[token])
        self.store.save(token,0,{**old,'version':1})
        with self.assertRaises(SessionConflict):self.store.save(token,0,{**old,'version':1})
    def test_redis_rest_commands_use_expiry_and_compare_and_set(self):
        store=RedisSessionStore('https://example.invalid','test-token',ttl=60)
        with patch.object(store,'command',return_value=json.dumps({'version':2})) as command:
            self.assertEqual(store.read('abc')['version'],2)
            command.assert_called_once_with('GETEX','hind:session:abc','EX',60)
        with patch.object(store,'command',return_value=0):
            with self.assertRaises(SessionConflict):store.save('abc',2,{'version':3})

if __name__=='__main__':unittest.main()
