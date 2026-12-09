"""Exercise real cipher results, deterministic traces and isolated browser sessions."""
import unittest
import uuid
from fastapi.testclient import TestClient
from algorithms import des
from api import app, SESSIONS

class EncryptionAPITests(unittest.TestCase):
    def setUp(self):
        self.client=TestClient(app)
        response=self.client.post('/api/session')
        self.assertEqual(response.status_code,200,response.text)
        self.assertTrue(response.json()['handshake']['verified'])

    def send(self,algorithm,text='Hello Hind',key=None,request_id=None):
        return self.client.post('/api/messages',json=dict(text=text,algorithm=algorithm,key=key or {},request_id=request_id or uuid.uuid4().hex))

    def test_all_algorithms_and_every_trace_frame(self):
        names=[a['name'] for a in self.client.get('/api/algorithms').json()]
        self.assertEqual(len(names),12)
        for name in (name for name in names if name!='Password Hashing'):
            with self.subTest(algorithm=name):
                response=self.send(name)
                self.assertEqual(response.status_code,200,response.text)
                m=response.json();meta=self.client.get(f"/api/messages/{m['id']}/journey").json()
                for stage in range(len(meta['stages'])):
                    for step in range(1,(meta['n_steps'] if stage==meta['loop'] else 1)+1):
                        frame=self.client.get(f"/api/messages/{m['id']}/frame",params={'stage':stage,'step':step})
                        self.assertEqual(frame.status_code,200,frame.text)
                        self.assertIn('operation',frame.json());self.assertTrue(frame.json()['html'])
                self.assertEqual(self.client.get('/api/session').json()['messages'][-1]['ct'],m['ct'])
                self.assertEqual(m['received'].upper().replace(' ',''),'HELLOHIND' if name!='Playfair' else 'HELXLOHIND') if name not in ['Hill','Row Transposition'] else None

    def test_randomized_results_are_idempotent_and_trace_matches(self):
        for algo in ['DES','Vernam','RSA']:
            token=uuid.uuid4().hex
            a=self.send(algo,'Hello مرحبا',request_id=token).json()
            b=self.send(algo,'Hello مرحبا',request_id=token).json()
            self.assertEqual(a,b)
            self.assertEqual(a['received'],'Hello مرحبا')
            session=SESSIONS[self.client.cookies['hind_session']]
            raw=session.messages[a['id']]
            if algo=='DES':
                meta=self.client.get(f"/api/messages/{a['id']}/journey").json()
                for part in range(meta['parts']):
                    result=self.client.get(f"/api/messages/{a['id']}/frame",params={'stage':4,'part':part}).json()['output']
                    self.assertEqual(result,a['ct'][part*16:(part+1)*16])
            if algo=='Vernam':
                result=self.client.get(f"/api/messages/{a['id']}/frame",params={'stage':1,'step':1}).json()['output']
                self.assertEqual(result,a['ct'][:2])
            if algo=='RSA':
                result=self.client.get(f"/api/messages/{a['id']}/frame",params={'stage':3}).json()['output']
                self.assertEqual(result,a['ct'])
            self.assertNotIn('key',a)

    def test_observer_is_server_redacted_and_read_only(self):
        m=self.send('Vernam','SECRET TEST TEXT').json()
        response=self.client.put('/api/observer',json={'enabled':True})
        self.assertEqual(response.status_code,200)
        self.assertNotIn('SECRET TEST TEXT',response.text)
        self.assertNotIn('received',response.text)
        self.assertNotIn('pad',response.text)
        self.assertNotIn('text',self.client.get('/api/session').json()['messages'][0])
        for suffix in ['journey','frame']:
            self.assertEqual(self.client.get(f"/api/messages/{m['id']}/{suffix}").status_code,403)
        self.assertEqual(self.send('DES').status_code,403)
        restored=self.client.put('/api/observer',json={'enabled':False}).json()
        self.assertEqual(restored['messages'][0]['text'],'SECRET TEST TEXT')

    def test_session_isolation_reset_validation_and_multiblock(self):
        a=self.send('DES','Long text '*30).json()
        meta=self.client.get(f"/api/messages/{a['id']}/journey").json()
        self.assertGreater(meta['parts'],1)
        other=TestClient(app);other.post('/api/session')
        self.assertEqual(other.get(f"/api/messages/{a['id']}/journey").status_code,404)
        for algo,key,text in [('Hill',{'K':[[1,2],[2,4]]},'abc'),('Affine',{'a':2},'abc'),('Row Transposition',{'key':'11'},'abc'),('Playfair',{},'مرحبا'),('DES',{},'   '),('RSA',{},'a\0b')]:
            self.assertEqual(self.send(algo,text,key).status_code,400)
        self.assertEqual(self.client.get(f"/api/messages/{a['id']}/frame?stage=100").status_code,400)
        self.client.delete('/api/session')
        self.assertEqual(self.client.get('/api/session').status_code,401)
        self.client.post('/api/session')
        self.assertEqual(self.client.get(f"/api/messages/{a['id']}/journey").status_code,404)

    def test_stepwise_handshake_computes_each_operation_and_redacts_secrets(self):
        state=self.client.post('/api/session?stepwise=true').json()
        self.assertFalse(state['connected'])
        self.assertEqual(state['handshake']['stage'],1)
        self.assertNotIn('shared_key',state['handshake'])
        self.assertNotIn('encrypted_key',state['handshake'])
        self.assertEqual(self.send('DES').status_code,409)
        state=self.client.post('/api/session/advance').json()
        key=state['handshake']['shared_key']
        self.assertEqual(len(key),16)
        self.assertEqual(state['handshake']['stage'],2)
        self.assertNotIn('encrypted_key',state['handshake'])
        state=self.client.post('/api/session/advance').json()
        self.assertEqual(state['handshake']['stage'],3)
        self.assertEqual(int(state['handshake']['encrypted_key'],16),pow(int(key,16),int(state['handshake']['exponent']),int(state['handshake']['modulus'],16)))
        self.assertFalse(state['connected'])
        state=self.client.post('/api/session/advance').json()
        self.assertTrue(state['connected'])
        self.assertEqual(state['handshake']['recovered_key'],key)
        self.assertEqual(state,self.client.post('/api/session/advance').json())
        public=self.client.put('/api/observer',json={'enabled':True}).json()
        self.assertNotIn('shared_key',public['handshake'])
        self.assertNotIn('recovered_key',public['handshake'])

    def test_original_matrix_table_and_grid_visualizations_are_returned(self):
        examples={'DES':(3,'sbx'),'RSA':(2,'eq'),'Monoalphabetic':(0,'amap'),
                  'Affine':(1,'cols'),'Playfair':(0,'grid sq'),'Hill':(0,'matrow'),
                  'Vigenère':(1,'amap'),'Vernam':(1,'bits8'),'Rail Fence':(0,'gridwrap'),
                  'Row Transposition':(0,'gridwrap')}
        for algo,(stage,css_class) in examples.items():
            message=self.send(algo).json()
            response=self.client.get(f"/api/messages/{message['id']}/frame",params={'stage':stage})
            self.assertEqual(response.status_code,200,response.text)
            self.assertIn(f'class="{css_class}"',response.json()['html'])

    def test_des_standard_vector(self):
        self.assertEqual(des.des_block(0x0123456789ABCDEF,0x133457799BBCDFF1),0x85E813540F0AB405)

if __name__=='__main__':unittest.main()
