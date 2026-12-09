"""AES-128 with CBC and inspectable FIPS-197 round transformations."""
import os


def mul(a,b):
    out=0
    for _ in range(8):
        if b&1:out^=a
        a=((a<<1)^ (0x11b if a&128 else 0))&255;b>>=1
    return out


def power(a,n):
    out=1
    while n:
        if n&1:out=mul(out,a)
        a=mul(a,a);n>>=1
    return out


def rot(x,n):return ((x<<n)|(x>>(8-n)))&255
S=[(lambda y:y^rot(y,1)^rot(y,2)^rot(y,3)^rot(y,4)^0x63)(power(x,254) if x else 0) for x in range(256)]
INV=[S.index(x) for x in range(256)]


def expand(key):
    if len(key)!=16:raise ValueError('AES-128 requires a 16-byte key (32 hex characters).')
    data=list(key);rc=1
    while len(data)<176:
        t=data[-4:]
        if len(data)%16==0:
            t=[S[x] for x in t[1:]+t[:1]];t[0]^=rc;rc=mul(rc,2)
        for x in t:data.append(data[-16]^x)
    return [data[i:i+16] for i in range(0,176,16)]


def block(data,key,decrypt=False):
    if len(data)!=16:raise ValueError('AES blocks must be 16 bytes.')
    keys=expand(key);s=list(data);trace=[]
    def record(label,previous):trace.append((label,bytes(previous),bytes(s)))
    def add(r):
        nonlocal s
        old=s;s=[x^y for x,y in zip(s,keys[r])];record(f'AddRoundKey {r}',old)
    def sub(inverse=False):
        nonlocal s
        old=s;s=[(INV if inverse else S)[x] for x in s];record('InvSubBytes' if inverse else 'SubBytes',old)
    def shift(inverse=False):
        nonlocal s
        old=s;s=[old[4*((c+(-r if inverse else r))%4)+r] for c in range(4) for r in range(4)];record('InvShiftRows' if inverse else 'ShiftRows',old)
    def mix(inverse=False):
        nonlocal s
        old=s;s=[];coeff=[14,11,13,9] if inverse else [2,3,1,1]
        for c in range(4):
            col=old[c*4:c*4+4]
            for r in range(4):
                value=0
                for j in range(4):value^=mul(col[j],coeff[(j-r)%4])
                s.append(value)
        record('InvMixColumns' if inverse else 'MixColumns',old)
    if decrypt:
        add(10)
        for r in range(9,-1,-1):
            shift(True);sub(True);add(r)
            if r:mix(True)
    else:
        add(0)
        for r in range(1,11):
            sub();shift()
            if r<10:mix()
            add(r)
    return bytes(s),trace


def xor(a,b):return bytes(x^y for x,y in zip(a,b))


def encrypt(text,key):
    data=text.encode();n=16-len(data)%16;data+=bytes([n])*n
    iv=os.urandom(16);prev=iv;out=b''
    for i in range(0,len(data),16):
        prev,_=block(xor(data[i:i+16],prev),key);out+=prev
    return iv,out


def decrypt(iv,data,key):
    if len(iv)!=16 or not data or len(data)%16:raise ValueError('AES needs a 16-byte IV and complete 16-byte ciphertext blocks.')
    out=b'';prev=iv
    for i in range(0,len(data),16):
        current=data[i:i+16];plain,_=block(current,key,True);out+=xor(plain,prev);prev=current
    n=out[-1]
    if not 1<=n<=16 or out[-n:]!=bytes([n])*n:raise ValueError('Invalid AES padding. Check the key, IV and ciphertext.')
    return out[:-n].decode('utf-8')
