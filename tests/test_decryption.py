"""Inverse traces use actual cipher operations, including original IVs and pads."""
import unittest
import uuid
from fastapi.testclient import TestClient
from api import app, SESSIONS
from decryption import context
from algorithms import classical as cl
from algorithms import des

class DecryptionTests(unittest.TestCase):
    def setUp(self):
        self.client=TestClient(app);self.client.post('/api/session')
    def request(self,algo,text,operation='encrypt',key=None,source=None,token=None):
        return self.client.post('/api/messages',json=dict(algorithm=algo,text=text,operation=operation,key=key or {},source_id=source,request_id=token or uuid.uuid4().hex))
    def test_all_algorithms_round_trip_and_inverse_visualizations(self):
        for algo in ['DES','RSA','Monoalphabetic','Affine','Vigenère','Vernam','Hill','Playfair','Rail Fence','Row Transposition']:
            with self.subTest(algo=algo):
                e=self.request(algo,'Hello Hind').json()
                response=self.request(algo,e['ct'],'decrypt',source=e['id'])
                self.assertEqual(response.status_code,200,response.text);d=response.json()
                self.assertEqual(d['operation'],'decrypt');self.assertEqual(d['result'],e['received'])
                self.assertEqual(d['ct'],e['ct'])
                meta=self.client.get(f"/api/messages/{d['id']}/journey").json()
                for stage in range(len(meta['stages'])):
                    samples={1,max(1,meta['n_steps']//2),meta['n_steps']} if stage==meta['loop'] else {1}
                    for step in samples:
                        f=self.client.get(f"/api/messages/{d['id']}/frame",params={'stage':stage,'step':step})
                        self.assertEqual(f.status_code,200,(algo,f.text));self.assertTrue(f.json()['html'])
                final=self.client.get(f"/api/messages/{d['id']}/frame",params={'stage':len(meta['stages'])-1}).json()
                self.assertEqual(final['output'],e['received'])
    def test_reverse_des_subkeys_and_inverse_hill_matrix(self):
        e=self.request('DES','abcdefghijk').json();d=self.request('DES',e['ct'],'decrypt',source=e['id']).json()
        session=SESSIONS[self.client.cookies['hind_session']];raw=session.messages[d['id']]
        for part in [0,1]:
            ctx=context(raw,part)
            self.assertEqual(ctx['subkeys'],des.generate_subkeys(int(raw['key']['k'],16))[::-1])
            self.assertEqual(ctx['out'],des.des_block(ctx['block'],int(raw['key']['k'],16),decrypt=True))
            self.assertEqual(ctx['plain'],ctx['out']^ctx['prev'])
        h=self.request('Hill','HELLO').json();d=self.request('Hill',h['ct'],'decrypt',source=h['id']).json()
        ctx=context(session.messages[d['id']],0)
        self.assertEqual(ctx['inverse'],cl.hill_inverse([[3,3],[2,5]]))
        frame=self.client.get(f"/api/messages/{d['id']}/frame?stage=2").json()
        self.assertIn('class="mat"',frame['html']);self.assertEqual(frame['output'],'HE')
    def test_manual_iv_pad_and_validation(self):
        session=SESSIONS[self.client.cookies['hind_session']]
        for algo,text in [('DES','abc'),('Vernam','Hello مرحبا')]:
            e=self.request(algo,text).json();raw=session.messages[e['id']]
            key={'iv':e['iv'],'k':raw['key']['k']} if algo=='DES' else {'pad':raw['key']['pad']}
            d=self.request(algo,e['ct'],'decrypt',key=key)
            self.assertEqual(d.status_code,200,d.text);self.assertEqual(d.json()['result'],text)
        for algo,text,key in [('DES','AA',{}),('DES','AA'*8,{'iv':'00'*8}),('Vernam','00',{}),('RSA','ZZ',{}),('Hill','ABC',{}),('Playfair','AJ',{}),('Row Transposition','AB',{})]:
            self.assertEqual(self.request(algo,text,'decrypt',key).status_code,400)
        e=self.request('DES','abc').json();iv=bytearray.fromhex(e['iv']);iv[-1]^=1
        bad=self.request('DES',e['ct'],'decrypt',{'iv':iv.hex()})
        self.assertEqual(bad.status_code,400);self.assertIn('padding',bad.json()['detail'])
    def test_result_privacy_idempotency_and_link_isolation(self):
        e=self.request('Vernam','PRIVATE DECRYPT RESULT').json();token=uuid.uuid4().hex
        d=self.request('Vernam',e['ct'],'decrypt',source=e['id'],token=token).json()
        self.assertEqual(d,self.request('Vernam',e['ct'],'decrypt',source=e['id'],token=token).json())
        other=TestClient(app);other.post('/api/session')
        r=other.post('/api/messages',json=dict(algorithm='Vernam',text=e['ct'],operation='decrypt',source_id=e['id'],request_id='other'))
        self.assertEqual(r.status_code,400)
        public=self.client.put('/api/observer',json={'enabled':True})
        self.assertNotIn('PRIVATE DECRYPT RESULT',public.text)
        self.assertNotIn('result',public.json()['messages'][-1])
        self.assertEqual(self.client.get(f"/api/messages/{d['id']}/frame").status_code,403)
        self.assertEqual(self.request('Vernam',e['ct'],'decrypt',source=e['id']).status_code,403)

if __name__=='__main__':unittest.main()
