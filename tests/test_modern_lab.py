import hashlib
import unittest
import uuid
from fastapi.testclient import TestClient
from api import app
from algorithms import aes


class ModernLabTests(unittest.TestCase):
    def setUp(self):
        self.client=TestClient(app)
        self.assertEqual(self.client.post('/api/session').status_code,200)

    def send(self,algo,text,operation,key=None,**extra):
        return self.client.post('/api/messages',json=dict(algorithm=algo,text=text,operation=operation,key=key or {},request_id=uuid.uuid4().hex,**extra))

    def inspect(self,m):
        for part in range(self.client.get(f"/api/messages/{m['id']}/journey").json()['parts']):
            meta=self.client.get(f"/api/messages/{m['id']}/journey",params={'part':part}).json()
            for stage in range(len(meta['stages'])):
                for step in range(1,(meta['n_steps'] if stage==meta['loop'] else 1)+1):
                    response=self.client.get(f"/api/messages/{m['id']}/frame",params=dict(part=part,stage=stage,step=step))
                    self.assertEqual(response.status_code,200,response.text)
                    self.assertTrue(response.json()['html'])

    def test_fips197_and_cbc_vectors(self):
        key=bytes.fromhex('000102030405060708090a0b0c0d0e0f')
        plain=bytes.fromhex('00112233445566778899aabbccddeeff')
        encrypted,trace=aes.block(plain,key)
        self.assertEqual(encrypted.hex(),'69c4e0d86a7b0430d8cdb78070b4c55a')
        self.assertEqual(aes.block(encrypted,key,True)[0],plain)
        self.assertEqual(trace[-1][2],encrypted)
        key=bytes.fromhex('2b7e151628aed2a6abf7158809cf4f3c')
        iv=bytes.fromhex('000102030405060708090a0b0c0d0e0f')
        plain=bytes.fromhex('6bc1bee22e409f96e93d7e117393172a')
        self.assertEqual(aes.block(aes.xor(plain,iv),key)[0].hex(),'7649abac8119b246cee98e9b12e9197d')

    def test_aes_roundtrip_frames_and_validation(self):
        text='Hello مرحبا 🔐 across multiple blocks'
        m=self.send('AES',text,'encrypt').json();self.assertEqual(m['received'],text);self.inspect(m)
        response=self.send('AES',m['ct'],'decrypt',source_id=m['id'])
        self.assertEqual(response.status_code,200,response.text)
        dec=response.json();self.assertEqual(dec['result'],text);self.inspect(dec)
        self.assertEqual(self.send('AES',m['ct'],'decrypt').status_code,400)
        self.assertEqual(self.send('AES',text,'encrypt',{'k':'ff'}).status_code,400)

    def test_hash_verify_and_one_way_validation(self):
        password='Sample password مرحبا'
        response=self.send('Password Hashing',password,'hash');self.assertEqual(response.status_code,200,response.text)
        m=response.json();self.inspect(m)
        name,count,salt,digest=m['ct'].split('$')
        self.assertEqual(hashlib.pbkdf2_hmac('sha256',password.encode(),bytes.fromhex(salt),int(count)).hex(),digest)
        self.assertNotEqual(self.send('Password Hashing',password,'hash').json()['ct'],m['ct'])
        for candidate,expected in [(password,'Password matches'),('wrong','Password does not match')]:
            response=self.send('Password Hashing',candidate,'verify',{'encoded':m['ct']})
            self.assertEqual(response.status_code,200,response.text)
            self.assertEqual(response.json()['result'],expected);self.inspect(response.json())
        self.assertEqual(self.send('Password Hashing',password,'decrypt').status_code,400)
        self.assertEqual(self.send('Password Hashing',password,'verify',{'encoded':'bad'}).status_code,400)
        self.client.put('/api/observer',json={'enabled':True})
        state=self.client.get('/api/session').json();self.assertNotIn(password,str(state))
        self.assertEqual(self.client.get(f"/api/messages/{m['id']}/frame").status_code,403)
