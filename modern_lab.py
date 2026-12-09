"""Saved AES and password-hashing operations and actual computation diagrams."""
import hashlib
import hmac
import os
from html import escape
from algorithms import aes

HASH='Password Hashing'


def parse_hex(value,label,size=None):
    try:
        if not isinstance(value,str):raise ValueError()
        data=bytes.fromhex(value)
    except ValueError:raise ValueError(f'{label} must be complete hexadecimal bytes.')
    if size and len(data)!=size:raise ValueError(f'{label} requires {size} bytes ({size*2} hex characters).')
    return data


def validate(algo,key):
    if algo=='AES':
        k=key.get('k','')
        if k:parse_hex(k,'AES key',16)
        return dict(k=k,iv=key.get('iv',''))
    encoded=key.get('encoded','')
    if not isinstance(encoded,str) or len(encoded)>512:raise ValueError('Invalid stored password hash.')
    return dict(encoded=encoded)


def unpack(encoded):
    try:
        name,count,salt,digest=encoded.split('$');count=int(count)
        if name!='pbkdf2_sha256' or not 10000<=count<=600000:raise ValueError()
        salt=parse_hex(salt,'Salt',16);digest=parse_hex(digest,'Digest',32)
    except (ValueError,AttributeError):raise ValueError('Use a stored pbkdf2_sha256$iterations$salt$digest hash from this lab.')
    return count,salt,digest


def process(text,algo,key,operation):
    m=dict(sender='student',text=text,algo=algo,key=dict(key),operation=operation)
    if algo=='AES':
        if operation not in ('encrypt','decrypt'):raise ValueError('Choose Encrypt or Decrypt for AES.')
        if operation=='encrypt':
            k=parse_hex(key['k'],'AES key',16) if key.get('k') else os.urandom(16)
            iv,ct=aes.encrypt(text,k);result=aes.decrypt(iv,ct,k)
        else:
            k=parse_hex(key.get('k',''),'AES key',16);iv=parse_hex(key.get('iv',''),'IV',16);ct=parse_hex(text,'Ciphertext');result=aes.decrypt(iv,ct,k)
        m.update(key={'k':k.hex()},iv=iv.hex().upper(),ct=ct.hex().upper(),received=result)
        if operation=='decrypt':m['result']=result
    else:
        if operation not in ('hash','verify'):raise ValueError('Password hashing supports Hash and Verify; hashes cannot be decrypted.')
        count,salt,expected=unpack(key.get('encoded','')) if operation=='verify' else (600000,os.urandom(16),None)
        digest=hashlib.pbkdf2_hmac('sha256',text.encode(),salt,count)
        encoded=f'pbkdf2_sha256${count}${salt.hex()}${digest.hex()}'
        result=('Password matches' if hmac.compare_digest(digest,expected) else 'Password does not match') if expected is not None else encoded
        m.update(key={'encoded':key.get('encoded','')},salt=salt.hex(),iterations=count,digest=digest.hex(),ct=key['encoded'] if expected is not None else encoded,result=result,received=result)
    return m


def context(m,part):
    c=dict(m=m,n_steps=1)
    if m['algo']=='AES':
        decrypt=m['operation']=='decrypt';k=bytes.fromhex(m['key']['k']);ct=bytes.fromhex(m['ct']);prev=bytes.fromhex(m['iv']) if part==0 else ct[(part-1)*16:part*16]
        data=m['received'].encode() if decrypt else m['text'].encode();n=16-len(data)%16;data+=bytes([n])*n
        plain=data[part*16:part*16+16];inp=ct[part*16:part*16+16] if decrypt else aes.xor(plain,prev)
        out,trace=aes.block(inp,k,decrypt)
        c.update(inp=inp,out=out,trace=trace,plain=plain,prev=prev,keys=aes.expand(k),n_steps=len(trace))
    else:
        salt=bytes.fromhex(m['salt']);password=m['text'].encode();u=hmac.digest(password,salt+b'\x00\x00\x00\x01','sha256');acc=u;steps=[(u,acc)]
        for _ in range(2):
            u=hmac.digest(password,u,'sha256');acc=aes.xor(acc,u);steps.append((u,acc))
        c.update(steps=steps,n_steps=3)
    return c


def grid(data,label):
    return f'<div class="lead">{escape(label)}</div><table class="mat">'+''.join('<tr>'+''.join(f'<td>{data[4*col+row]:02X}</td>' for col in range(4))+'</tr>' for row in range(4))+'</table>'


def render(c,stage,step):
    m=c['m']
    if m['algo']=='AES':
        dec=m['operation']=='decrypt'
        if stage==0:
            inp=m['ct'] if dec else m['text'];op='Read the ciphertext block.' if dec else 'Encode UTF-8, add PKCS#7 padding, then XOR this block with the IV or previous ciphertext block.';out=c['inp'].hex();visual=grid(c['inp'],'AES state · column-major bytes')+grid(c['prev'],'CBC IV / previous ciphertext')
        elif stage==1:
            inp=m['key']['k'];op='Expand the 128-bit key into 11 round keys using RotWord, SubWord and Rcon.';out='\n'.join(bytes(k).hex() for k in c['keys']);visual=''.join(grid(k,f'Round key {i}') for i,k in enumerate(c['keys']))
        elif stage==2:
            op,before,after=c['trace'][step-1];inp=before.hex();out=after.hex();visual=grid(before,'Input state')+grid(after,op+' · output state')
            if op.startswith('AddRoundKey'):visual+=grid(c['keys'][int(op.split()[-1])],'Round key · XOR with input state')
        else:
            inp=c['out'].hex();op='XOR with the IV / previous ciphertext; remove PKCS#7 padding from the final message and decode UTF-8.' if dec else 'Save this ciphertext block. The receiver decrypts with the saved key and IV.';out=m['received'] if dec else m['ct'];visual=grid(c['out'],'AES block output')
    else:
        if stage==0:inp='Password encoded as UTF-8';op='Generate a fresh 16-byte salt. Store the salt and iteration count alongside the hash.';out=f"Salt: {m['salt']}\nIterations: {m['iterations']}";visual=''
        elif stage==1:
            u,acc=c['steps'][step-1];inp=m['salt']+'00000001' if step==1 else c['steps'][step-2][0].hex();op=f'U{step} = HMAC-SHA256(password, '+('salt || INT32_BE(1))' if step==1 else f'U{step-1})')+'; XOR into the derived-key accumulator.';out=f'U{step}: {u.hex()}\nAccumulator: {acc.hex()}';visual=''
        elif stage==2:inp='First three iterations shown individually';op=f"Continue the same HMAC chain and XOR through all {m['iterations']:,} iterations. The digest below is the actual complete PBKDF2 result.";out=m['digest'];visual=''
        else:inp=m['digest'];op='Recompute with the stored salt and iteration count, then compare digests using constant-time comparison. No decryption exists.' if m['operation']=='verify' else 'Store algorithm, iteration count, salt and digest. A password is verified by recomputing, never by decrypting.';out=m['result'];visual=''
    visual+=f'<div class="lead">{escape(op)}</div><div class="formula"><code>{escape(str(out))}</code></div>'
    return inp,op,out,visual


def registry(algo):
    return dict(group='Modern' if algo=='AES' else 'Password security',note='AES-128: 16-byte blocks, ten rounds, CBC with PKCS#7 padding.' if algo=='AES' else 'PBKDF2-HMAC-SHA256 with a random salt and 600,000 iterations. One-way: hash or verify a password.',stages=['1 · Prepare block','2 · Key expansion','3 · AES transformations','4 · Result'] if algo=='AES' else ['1 · Salt','2 · HMAC iterations','3 · Full derivation','4 · Store / verify'],loop=2 if algo=='AES' else 1,final=3,step='Transformation' if algo=='AES' else 'Iteration',ctx=context,parts=lambda m:len(m['ct'])//32 if algo=='AES' else 1,part='Block' if algo=='AES' else '')
