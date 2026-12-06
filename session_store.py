"""Shared session persistence for serverless deployments, using Redis REST and JSON."""
import json
import os
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

class StoreUnavailable(RuntimeError):pass
class SessionConflict(RuntimeError):pass

# Compare-and-set keeps concurrent workers from silently overwriting each other.
SAVE_SCRIPT="""
local raw = redis.call('GET', KEYS[1])
if not raw then return -1 end
local old = cjson.decode(raw)
if old.version ~= tonumber(ARGV[1]) then return 0 end
redis.call('SET', KEYS[1], ARGV[2], 'EX', ARGV[3])
return 1
"""

class RedisSessionStore:
    def __init__(self,url,token,ttl=28800):
        if not url.startswith('https://'):raise StoreUnavailable('Redis REST must use HTTPS.')
        self.url=url.rstrip('/');self.token=token;self.ttl=ttl
    @staticmethod
    def key(token):return 'hind:session:'+token
    def command(self,*args):
        request=Request(self.url,data=json.dumps(args).encode(),headers={'Authorization':'Bearer '+self.token,'Content-Type':'application/json'},method='POST')
        try:
            with urlopen(request,timeout=10) as response:data=json.load(response)
            if 'error' in data:raise StoreUnavailable('Session storage rejected the request.')
            return data.get('result')
        except (HTTPError,URLError,TimeoutError,ValueError) as exc:
            raise StoreUnavailable('Session storage is temporarily unavailable. Please retry.') from exc
    def read(self,token):
        value=self.command('GETEX',self.key(token),'EX',self.ttl)
        if value is None:return None
        try:return json.loads(value)
        except (ValueError,TypeError) as exc:raise StoreUnavailable('Invalid session record.') from exc
    def create(self,token,data):
        if self.command('SET',self.key(token),json.dumps(data),'EX',self.ttl,'NX')!='OK':
            raise StoreUnavailable('Could not create the session. Please retry.')
    def save(self,token,expected,data):
        result=self.command('EVAL',SAVE_SCRIPT,1,self.key(token),expected,json.dumps(data),self.ttl)
        if result==-1:raise SessionConflict('Your session expired. Start a new connection.')
        if result!=1:raise SessionConflict('Your session changed in another request. Please retry.')
    def delete(self,token):self.command('DEL',self.key(token))


def configured_store():
    url=os.environ.get('UPSTASH_REDIS_REST_URL') or os.environ.get('KV_REST_API_URL')
    token=os.environ.get('UPSTASH_REDIS_REST_TOKEN') or os.environ.get('KV_REST_API_TOKEN')
    if url and token:return RedisSessionStore(url,token)
    return None


def pack(session,version):
    crypto={k:({'bytes':v.hex()} if isinstance(v,bytes) else v) for k,v in vars(session.crypto).items()}
    messages={mid:{k:v for k,v in m.items() if not k.startswith('_')} for mid,m in session.messages.items()}
    return dict(version=version,crypto=crypto,handshake=session.handshake,messages=messages,observer=session.observer)


def unpack(data):
    crypto={k:bytes.fromhex(v['bytes']) if isinstance(v,dict) and set(v)=={'bytes'} else v for k,v in data['crypto'].items()}
    return crypto,data['handshake'],data.get('messages',{}),data.get('observer',False),data['version']
