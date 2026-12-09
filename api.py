"""Same-origin API for the React encryption chat. Run: python -m uvicorn api:app."""
from dataclasses import dataclass, field
from pathlib import Path
from threading import RLock
from time import monotonic
from types import SimpleNamespace
from typing import Literal
import os
import secrets

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from algorithms import classical as cl
from algorithms import rsa
from encryption_service import encrypt_message
from decryption import decrypt_message, DECRYPT_ALGOS, render as decrypt_frame
from trace_summary import summary
from views import ALGOS
import modern_lab
ALGOS.update({name:modern_lab.registry(name) for name in ('AES',modern_lab.HASH)})
DECRYPT_ALGOS['AES']=ALGOS['AES']
from session_store import configured_store, pack, unpack, StoreUnavailable, SessionConflict

ROOT = Path(__file__).parent
app = FastAPI(title='Secure chat with Eng. Hind', docs_url='/api/docs', openapi_url='/api/openapi.json')
LOCK = RLock()
TTL = 8 * 60 * 60
MAX_SESSIONS = 100
STORE = configured_store()

@dataclass
class Session:
    crypto: object
    handshake: dict
    messages: dict = field(default_factory=dict)
    touched: float = field(default_factory=monotonic)
    observer: bool = False
    lock: object = field(default_factory=RLock)
    token: str = ""
    version: int = 0

SESSIONS: dict[str, Session] = {}

class MessageInput(BaseModel):
    text: str = Field(min_length=1, max_length=20000)
    algorithm: str
    operation: Literal['encrypt','decrypt','hash','verify'] = 'encrypt'
    source_id: str | None = Field(default=None,max_length=80)
    key: dict = Field(default_factory=dict)
    request_id: str = Field(min_length=1, max_length=80)

class ObserverInput(BaseModel):
    enabled: bool

@app.middleware('http')
async def headers(request: Request, call_next):
    origin = request.headers.get('origin')
    if request.method in ('POST', 'DELETE', 'PUT') and origin:
        allowed = {str(request.base_url).rstrip('/'), 'http://127.0.0.1:5173', 'http://localhost:5173'}
        if os.environ.get('VERCEL'):
            for host in [request.headers.get('x-forwarded-host','').split(',')[0].strip(),os.environ.get('VERCEL_URL'),os.environ.get('VERCEL_PROJECT_PRODUCTION_URL')]:
                if host:allowed.add('https://'+host)
        if origin not in allowed:
            return Response('Origin is not allowed', status_code=403)
    response = await call_next(request)
    response.headers['X-Content-Type-Options'] = 'nosniff'
    if request.url.path.startswith('/api/'):
        response.headers['Cache-Control'] = 'no-store'
    return response

def require_storage():
    if os.environ.get('VERCEL') and STORE is None:
        raise HTTPException(503, 'Connect a Redis database and configure the session storage environment variables before using the deployed chat.')

def persist(session):
    if STORE is not None:
        try:STORE.save(session.token,session.version,pack(session,session.version+1))
        except SessionConflict as exc:raise HTTPException(409,str(exc)) from exc
        except StoreUnavailable as exc:raise HTTPException(503,str(exc)) from exc
        session.version+=1

def current(request, require_connected=True):
    require_storage()
    token=request.cookies.get('hind_session')
    if not token:raise HTTPException(401, 'Your session expired. Start a new connection.')
    if STORE is not None:
        try:data=STORE.read(token)
        except StoreUnavailable as exc:raise HTTPException(503,str(exc)) from exc
        if data is None:raise HTTPException(401, 'Your session expired. Start a new connection.')
        crypto,handshake,messages,observer,version=unpack(data)
        session=Session(SimpleNamespace(**crypto),handshake,messages=messages,observer=observer,token=token,version=version)
    else:
        with LOCK:
            session=SESSIONS.get(token)
            if not session or monotonic()-session.touched>TTL:
                if session:SESSIONS.pop(token,None)
                raise HTTPException(401,'Your session expired. Start a new connection.')
            session.touched=monotonic()
    if require_connected and not session.handshake.get('verified'):
        raise HTTPException(409, 'Complete the RSA key exchange first.')
    return session

def public_message(m, observer=False):
    value = {k: m[k] for k in ('id', 'algo', 'ct', 'request_id')}
    value['operation']=m.get('operation','encrypt')
    if 'iv' in m: value['iv'] = m['iv']
    if not observer:
        value.update(text=m['text'], received=m['received'],result=m.get('result',m['ct']))
    return value

def session_data(session):
    handshake=dict(session.handshake)
    if not session.observer:
        if hasattr(session.crypto,'student_key'):handshake['shared_key']=session.crypto.student_key.hex().upper()
        if hasattr(session.crypto,'hind_key'):handshake['recovered_key']=session.crypto.hind_key.hex().upper()
    return dict(connected=bool(handshake['verified']), observer=session.observer, handshake=handshake,
                messages=[public_message(m, session.observer) for m in session.messages.values()])

def advance_handshake(session):
    """Each call performs the next real operation, without re-generating prior values."""
    stage=session.handshake['stage']
    if stage==1:
        session.crypto.student_key=os.urandom(8)
    elif stage==2:
        encrypted=rsa.encrypt(int.from_bytes(session.crypto.student_key,'big'),session.crypto.pub)
        session.handshake['encrypted_key']=f'{encrypted:X}'
    elif stage==3:
        session.crypto.hind_key=rsa.decrypt(int(session.handshake['encrypted_key'],16),session.crypto.priv).to_bytes(8,'big')
        if session.crypto.hind_key!=session.crypto.student_key:raise HTTPException(500,'Session key verification failed.')
        session.handshake['verified']=True
    else:return
    session.handshake['stage']=stage+1

@app.get('/api/algorithms')
def algorithms():
    return [dict(name=name, group=info['group'], note=info['note']) for name, info in ALGOS.items()]

@app.get('/api/session')
def get_session(request: Request):
    session=current(request, require_connected=False)
    with session.lock: return session_data(session)

@app.post('/api/session')
def create_session(request: Request, response: Response, stepwise: bool=False):
    require_storage()
    with LOCK:
        expired=[token for token,s in SESSIONS.items() if monotonic()-s.touched > TTL]
        for token in expired: SESSIONS.pop(token, None)
        old=request.cookies.get('hind_session')
        if STORE is None and len(SESSIONS) >= MAX_SESSIONS and old not in SESSIONS:
            raise HTTPException(503, 'The demo is busy. Please try again shortly.')
    pub,priv,_=rsa.generate_keys(1024)
    spub,spriv,_=rsa.generate_keys(1024)
    crypto=SimpleNamespace(pub=pub,priv=priv,spub=spub,spriv=spriv)
    session=Session(crypto,dict(stage=1,exponent=str(pub[0]),modulus=f'{pub[1]:X}',
                               student_modulus=f'{spub[1]:X}',verified=False))
    if not stepwise:
        while not session.handshake['verified']:advance_handshake(session)
    token=secrets.token_urlsafe(32)
    session.token=token
    if STORE is not None:
        try:
            STORE.create(token,pack(session,0))
            if old:STORE.delete(old)
        except StoreUnavailable as exc:raise HTTPException(503,str(exc)) from exc
    else:
        with LOCK:
            SESSIONS.pop(old,None)
            SESSIONS[token]=session
    response.set_cookie('hind_session',token,httponly=True,samesite='strict',secure=request.url.scheme=='https' or bool(os.environ.get('VERCEL')),max_age=TTL)
    return session_data(session)

@app.post('/api/session/advance')
def next_handshake_step(request: Request):
    session=current(request, require_connected=False)
    with session.lock:
        advance_handshake(session)
        persist(session)
        return session_data(session)

@app.delete('/api/session')
def delete_session(request: Request, response: Response):
    token=request.cookies.get('hind_session')
    if STORE is not None and token:
        try:STORE.delete(token)
        except StoreUnavailable as exc:raise HTTPException(503,str(exc)) from exc
    with LOCK:SESSIONS.pop(token,None)
    response.delete_cookie('hind_session')
    return {'connected':False}

@app.put('/api/observer')
def observer(request: Request, body: ObserverInput):
    session=current(request)
    with session.lock:
        session.observer=body.enabled
        persist(session)
        return session_data(session)

def validate_key(algo,key):
    def integer(name,lo,hi,default):
        value=key.get(name,default)
        if type(value) is not int or not lo <= value <= hi: raise ValueError(f'{name} must be a whole number from {lo} to {hi}.')
        return value
    if algo in ('AES',modern_lab.HASH):return modern_lab.validate(algo,key)
    if algo in ('DES','RSA','Vernam'):return {}
    if algo in ('Monoalphabetic','Vigenère','Playfair'):
        defaults={'Monoalphabetic':'ZEBRAS','Vigenère':'DECEPTIVE','Playfair':'MONARCHY'}
        value=key.get('keyword',defaults[algo])
        if not isinstance(value,str) or len(value)>256 or not cl.letters_only(value):raise ValueError('Enter a keyword with at least one English letter (maximum 256 characters).')
        return {'keyword':cl.letters_only(value)}
    if algo=='Affine':
        a=integer('a',1,25,5);b=integer('b',0,25,8)
        if a not in cl.VALID_A:raise ValueError('a must have no common factor with 26.')
        return {'a':a,'b':b}
    if algo=='Rail Fence':return {'depth':integer('depth',2,6,3)}
    if algo=='Row Transposition':
        value=key.get('key','4312567')
        if not isinstance(value,str) or not 2<=len(value)<=9 or not cl.row_key_ok(value):raise ValueError('Use each digit from 1 to n exactly once, for example 4312567.')
        return {'key':value}
    matrix=key.get('K',[[3,3],[2,5]])
    if not isinstance(matrix,list) or len(matrix)!=2 or any(not isinstance(row,list) or len(row)!=2 or any(type(v) is not int for v in row) for row in matrix):raise ValueError('Enter a 2 × 2 matrix of whole numbers.')
    matrix=[[v%26 for v in row] for row in matrix]
    if not cl.hill_key_ok(matrix):raise ValueError('This matrix has no inverse modulo 26. Try 3 3 2 5.')
    return {'K':matrix}

@app.post('/api/messages')
def send_message(request: Request, body: MessageInput):
    session=current(request)
    with session.lock:
        if session.observer:raise HTTPException(403,'Turn off eavesdropper view to send a message.')
        # Retries reuse the original randomized result instead of producing another IV or pad.
        for m in session.messages.values():
            if m['request_id']==body.request_id:return public_message(m)
        if len(session.messages)>=100:raise HTTPException(400,'Start a new session after 100 messages.')
        if body.algorithm not in ALGOS:raise HTTPException(400,'Choose a supported algorithm.')
        if not body.text.strip():raise HTTPException(400,'Enter a message before sending.')
        if '\0' in body.text:raise HTTPException(400,'Null characters are not supported in messages.')
        if body.operation in ('encrypt','hash','verify') and len(body.text)>2000:raise HTTPException(400,'Encryption messages are limited to 2,000 characters.')
        if body.operation=='encrypt' and body.algorithm in ('Playfair','Hill') and not cl.letters_only(body.text):raise HTTPException(400,'This cipher needs at least one English letter.')
        try:
            if body.algorithm in ('AES',modern_lab.HASH):
                key=validate_key(body.algorithm,body.key)
                if body.source_id:
                    source=session.messages.get(body.source_id)
                    if source is None or source['algo']!=body.algorithm or source['operation']!='encrypt' or body.operation!='decrypt' or body.text!=source['ct']:
                        raise ValueError('Choose a matching encrypted message from this session.')
                    key=dict(source['key'],iv=source['iv'])
                m=modern_lab.process(body.text,body.algorithm,key,body.operation)
            elif body.operation in ('hash','verify'):
                raise ValueError('Hash and Verify require Password Hashing.')
            elif body.operation=='decrypt':
                if body.source_id:
                    source=session.messages.get(body.source_id)
                    if source is None or source.get('operation','encrypt')!='encrypt' or source['algo']!=body.algorithm:
                        raise ValueError('Choose an encrypted message from this session.')
                    if body.text!=source['ct']:raise ValueError('The linked ciphertext must match the saved encryption result.')
                    key=dict(source['key'])
                    if 'iv' in source:key['iv']=source['iv']
                else:
                    key=validate_key(body.algorithm,body.key)
                    if body.algorithm=='DES':key.update(iv=body.key.get('iv',''),k=body.key.get('k',''))
                    if body.algorithm=='Vernam':key['pad']=body.key.get('pad','')
                m=decrypt_message(session.crypto,body.text,body.algorithm,key)
            else:
                key=validate_key(body.algorithm,body.key)
                m=encrypt_message(session.crypto,body.text,body.algorithm,key)
                m['operation']='encrypt'
        except (ValueError,UnicodeError,OverflowError) as exc:raise HTTPException(400,str(exc)) from exc
        m.update(id=secrets.token_hex(12),request_id=body.request_id)
        session.messages[m['id']]=m
        persist(session)
        return public_message(m)

def message_context(session,message_id,part):
    m=session.messages.get(message_id)
    if m is None:raise HTTPException(404,'Message not found in this session.')
    info=(DECRYPT_ALGOS if m.get('operation')=='decrypt' else ALGOS)[m['algo']]
    if not 0<=part<info['parts'](m):raise HTTPException(400,'Invalid block or chunk.')
    contexts=m.setdefault('_contexts',{})
    if part not in contexts:contexts[part]=info['ctx'](m,part)
    return m,info,contexts[part]

@app.get('/api/messages/{message_id}/journey')
def journey(request: Request,message_id: str,part: int=0):
    session=current(request)
    with session.lock:
        if session.observer:raise HTTPException(403,'Internal steps are hidden in eavesdropper view.')
        m,info,ctx=message_context(session,message_id,part)
        return dict(stages=info['stages'],loop=info['loop'],final=info['final'],n_steps=ctx['n_steps'],
                    parts=info['parts'](m),part_label=info['part'],step_label=info['step'],part=part)

@app.get('/api/messages/{message_id}/frame')
def frame(request: Request,message_id: str,stage: int=0,step: int=1,part: int=0):
    session=current(request)
    with session.lock:
        if session.observer:raise HTTPException(403,'Internal steps are hidden in eavesdropper view.')
        m,info,ctx=message_context(session,message_id,part)
        if not 0<=stage<len(info['stages']) or not 1<=step<=(ctx['n_steps'] if stage==info['loop'] else 1):raise HTTPException(400,'Invalid computation step.')
        if m['algo'] in ('AES',modern_lab.HASH):
            inp,operation,out,visual=modern_lab.render(ctx,stage,step)
        elif m.get('operation')=='decrypt':
            inp,operation,out,visual=decrypt_frame(ctx,stage,step)
        else:
            inp,operation,out=summary(m,ctx,stage,step)
            visual=info['view'](ctx,stage,step)
        return dict(input=str(inp),operation=str(operation),output=str(out),html=visual)

@app.get('/api/health')
def health():return {'status':'ok','session_storage':'redis' if STORE is not None else 'missing' if os.environ.get('VERCEL') else 'memory'}

app.mount('/assets',StaticFiles(directory=ROOT/'assets'),name='characters')
if (ROOT/'dist'/'static').exists():app.mount('/static',StaticFiles(directory=ROOT/'dist'/'static'),name='frontend-assets')

@app.get('/')
def index():
    if not (ROOT/'dist'/'index.html').exists():raise HTTPException(503,'Build the React interface first: npm install && npm run build')
    return FileResponse(ROOT/'dist'/'index.html')
