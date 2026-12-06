"""Actual inverse operations and educational traces for all ten supported ciphers."""
from html import escape
from algorithms import classical as cl
from algorithms import des
from algorithms import rsa
import views as v


def hex_bytes(value, label):
    if not isinstance(value,str):raise ValueError(f'{label} must be hexadecimal text.')
    try:return bytes.fromhex(value)
    except ValueError as exc:raise ValueError(f'{label} must contain complete hexadecimal bytes.') from exc


def decrypt_message(session,text,algo,key):
    m=dict(sender='student',algo=algo,text=text,key=dict(key),operation='decrypt',ct=text)
    if algo=='DES':
        ct=hex_bytes(text,'Ciphertext');iv=hex_bytes(key.get('iv',''),'IV')
        k=hex_bytes(key.get('k') or session.hind_key.hex(),'DES key')
        if len(iv)!=8 or len(k)!=8:raise ValueError('DES requires an 8-byte IV and an 8-byte key (16 hex characters each).')
        if not ct or len(ct)%8:raise ValueError('DES ciphertext must contain complete 8-byte blocks.')
        previous=int.from_bytes(iv,'big');plain=b''
        for start in range(0,len(ct),8):
            block=int.from_bytes(ct[start:start+8],'big')
            plain+=(des.des_block(block,int.from_bytes(k,'big'),decrypt=True)^previous).to_bytes(8,'big')
            previous=block
        n=plain[-1]
        if not 1<=n<=8 or plain[-n:]!=bytes([n])*n:raise ValueError('Invalid DES padding. Check the ciphertext, IV and key.')
        result=plain[:-n].decode('utf-8')
        m.update(ct=ct.hex().upper(),iv=iv.hex().upper(),key={'k':k.hex()},_padded=plain)
    elif algo=='RSA':
        tokens=text.split();d,n=session.priv;e=session.pub[0]
        try:
            if not tokens or any(not token or any(ch not in '0123456789abcdefABCDEF' for ch in token) for token in tokens):raise ValueError()
            chunks=[int(token,16) for token in tokens]
        except ValueError as exc:raise ValueError('Enter hexadecimal RSA chunks separated by spaces.') from exc
        if any(c>=n for c in chunks):raise ValueError('Each RSA chunk must be smaller than the session modulus n.')
        result=rsa.decrypt_text(chunks,(d,n))
        m.update(ct=' '.join(f'{c:X}' for c in chunks),chunks=chunks,key={'e':e,'n':n,'d':d})
    elif algo=='Vernam':
        data=hex_bytes(text,'Ciphertext');pad=hex_bytes(key.get('pad',''),'One-time pad')
        if not data or len(pad)!=len(data):raise ValueError('The original one-time pad must have exactly one byte per ciphertext byte.')
        result=cl.vernam(data,pad).decode('utf-8');m.update(ct=data.hex(' ').upper(),key={'pad':pad.hex()})
    elif algo in ('Hill','Playfair'):
        ct=''.join(text.split()).upper()
        alphabet=cl.A.replace('J','') if algo=='Playfair' else cl.A
        if not ct or len(ct)%2 or any(ch not in alphabet for ch in ct):raise ValueError(f'{algo} ciphertext must contain complete English letter pairs'+(' (I/J share I).' if algo=='Playfair' else '.'))
        result=cl.playfair_decrypt(ct,key['keyword']) if algo=='Playfair' else cl.hill_decrypt(ct,key['K'])
        m['ct']=ct
    elif algo=='Monoalphabetic':result=cl.mono_decrypt(text.upper(),key['keyword']);m['ct']=text.upper()
    elif algo=='Affine':result=cl.affine_decrypt(text.upper(),key['a'],key['b']);m['ct']=text.upper()
    elif algo=='Vigenère':result=cl.vigenere(text,key['keyword'],decrypt=True);m['ct']=text.upper()
    elif algo=='Rail Fence':result=cl.rail_decrypt(text,key['depth'])
    elif algo=='Row Transposition':
        if len(text)%len(key['key']):raise ValueError('Row Transposition ciphertext length must be a multiple of the key length.')
        result=cl.row_decrypt(text,key['key'])
    else:raise ValueError('Unsupported decryption algorithm.')
    m.update(result=result,received=result)
    return m


def context(m,part):
    algo=m['algo'];c={'m':m,'b':part}
    if algo=='DES':
        data=bytes.fromhex(m['ct']);block=int.from_bytes(data[part*8:part*8+8],'big')
        prev=int(m['iv'],16) if part==0 else int.from_bytes(data[(part-1)*8:part*8],'big')
        out,rounds=des.des_block(block,int(m['key']['k'],16),decrypt=True,trace=True)
        ip=des.permute(block,des.IP,64)
        c.update(data=data,block=block,prev=prev,ip=ip,out=out,plain=out^prev,
                 states=[(ip>>32,ip&0xFFFFFFFF)]+[(int(r['L'],16),int(r['R'],16)) for r in rounds],
                 subkeys=des.generate_subkeys(int(m['key']['k'],16))[::-1],n_steps=16)
    elif algo=='RSA':
        value=m['chunks'][part];d=m['key']['d'];n=m['key']['n'];r=1;steps=[]
        for bit in bin(d)[2:]:
            before=r;square=r*r%n;r=square*value%n if bit=='1' else square
            steps.append((bit,before,square,r))
        c.update(value=value,steps=steps,back=r,n_steps=len(steps))
    elif algo=='Vernam':
        data=bytes.fromhex(m['ct']);pad=bytes.fromhex(m['key']['pad'])
        c.update(data=data,pad=pad,out=cl.vernam(data,pad),n_steps=len(data))
    elif algo in ('Monoalphabetic','Affine','Vigenère'):
        text=m['ct'];idx=[i for i,ch in enumerate(text) if ch in cl.A]
        c.update(idx=idx,n_steps=max(1,len(idx)))
        if algo=='Monoalphabetic':c['alphabet']=cl.mono_alphabet(m['key']['keyword'])
        if algo=='Affine':c['inverse']=pow(m['key']['a'],-1,26)
        if algo=='Vigenère':c['stream']=cl.vigenere_stream(text,m['key']['keyword'])
    elif algo=='Hill':
        c.update(inverse=cl.hill_inverse(m['key']['K']),pairs=[m['ct'][i:i+2] for i in range(0,len(m['ct']),2)],n_steps=len(m['ct'])//2)
    elif algo=='Playfair':
        sq=cl.playfair_square(m['key']['keyword']);pairs=[m['ct'][i:i+2] for i in range(0,len(m['ct']),2)]
        c.update(square=sq,pairs=pairs,recovered=[cl.playfair_pair(sq,p,decrypt=True) for p in pairs],n_steps=len(pairs))
    elif algo=='Rail Fence':
        pattern=cl.rail_pattern(len(m['ct']),m['key']['depth']);order=[i for r in range(m['key']['depth']) for i in range(len(pattern)) if pattern[i]==r]
        c.update(pattern=pattern,order=order,n_steps=len(order))
    elif algo=='Row Transposition':
        key=m['key']['key'];rows=len(m['ct'])//len(key);order=cl.row_order(key)
        columns={col:m['ct'][i*rows:(i+1)*rows] for i,col in enumerate(order)}
        c.update(rows=rows,order=order,columns=columns,n_steps=len(key))
    return c


def text_table(label,value):return v.eq_table([(label,'',escape(str(value)),'res')])

def finish(c):
    m=c['m'];note='Decode the recovered bytes as UTF-8.'
    if m['algo']=='DES':note='Combine the recovered blocks, verify and remove PKCS#7 padding, then decode UTF-8.'
    if m['algo'] in ('Hill','Playfair','Row Transposition'):note='Keep the recovered padding letters. Ciphertext alone cannot identify which fillers belonged to the original message.'
    return m['ct'],note,m['result'],v.lead(note)+text_table('Recovered plaintext',m['result'])


def render(c,stage,step):
    m=c['m'];algo=m['algo'];key=m['key'];ct=m['ct'];result=m['result'];info=DECRYPT_ALGOS[algo]
    if stage==len(info['stages'])-1:return finish(c)
    if algo=='DES':
        if stage==0:
            return ct,'Read the selected 64-bit ciphertext block.',v.hx(c['block'],64),v.byte_rows(c['data'],8,selected=c['b'])
        if stage==1:
            return v.hx(c['block'],64),'Apply the initial permutation to the ciphertext block.',v.hx(c['ip'],64),v.bit_rows(c['block'],64,['cipher 1–32','cipher 33–64'])+v.bit_rows(c['ip'],64,['L₀','R₀'],prev=c['block'])+v.legend(True)
        if stage==2:
            left,right=c['states'][step-1];nl,nr=c['states'][step];k=c['subkeys'][step-1]
            e,x,sboxes,s_out,f=v.feistel_steps(right,k)
            op=f'Decryption round {step}: use encryption subkey K{17-step}. Apply the same Feistel function with keys in reverse order.'
            html=v.lead(op)+v.progress(16,step)+v.eq_table([
                ('Previous halves','L | R',f'{left:08X} | {right:08X}',''),
                ('Reversed encryption subkey',f'K{17-step}',v.hx(k,48),'on'),
                ('Expansion E','E(R)',v.hx(e,48),''),('XOR with key','⊕',v.hx(x,48),''),
                ('S-box substitution','S',v.hx(s_out,32),''),('Permutation P','f',v.hx(f,32),''),
                ('New halves','L′ | R′',f'{nl:08X} | {nr:08X}','res')])
            html+='<div class="sbx">'+''.join(f'<div>S{i+1}<br>{chunk:06b}<br>r{row} c{col}<br><b>{out:X}</b></div>' for i,(chunk,row,col,out) in enumerate(sboxes))+'</div>'
            html+=v.bit_rows((nl<<32)|nr,64,['L′','R′'],prev=(left<<32)|right)+v.legend(True)
            return f'{left:08X} | {right:08X}',op,f'{nl:08X} | {nr:08X}',html
        if stage==3:
            left,right=c['states'][-1];swapped=(right<<32)|left
            return v.hx(swapped,64),'Swap the final halves and apply FP to recover the block before CBC XOR.',v.hx(c['out'],64),v.bit_rows(swapped,64,['R₁₆','L₁₆'])+v.bit_rows(c['out'],64,['after FP',''],prev=swapped)+v.legend(True)
        op='Undo CBC: XOR the decrypted block with the IV (first block) or the previous ciphertext block.'
        return v.hx(c['out'],64),op,v.hx(c['plain'],64),v.lead(op)+v.eq_table([('DES inverse output','D(C)',v.hx(c['out'],64),''),('IV / previous ciphertext','⊕',v.hx(c['prev'],64),''),('Recovered padded block','P',v.hx(c['plain'],64),'res')])+v.bit_rows(c['plain'],64,['plaintext 1–32','plaintext 33–64'],prev=c['out'])+v.legend(True)
    if algo=='RSA':
        if stage==0:return ct,'Select one ciphertext integer smaller than n.',str(c['value']),v.eq_table([('Ciphertext chunk','c',v.big(c['value']),''),('Modulus','n',v.big(key['n']),'')])
        if stage==1:return 'Receiver’s saved RSA key','Use the private exponent d rather than the public exponent e.',str(key['d']),v.eq_table([('Private exponent','d',v.big(key['d']),''),('Modulus','n',v.big(key['n']),''),('Inverse operation','m =','cᵈ mod n','res')])
        bit,before,square,out=c['steps'][step-1];op=f'Private exponent bit {step} = {bit}: square modulo n'+(' and multiply by ciphertext c modulo n.' if bit=='1' else '.')
        html=v.lead(op)+v.eq_table([('Accumulator before','r',v.big(before),''),('Square','r² mod n',v.big(square),''),('Bit','d bit',bit,'on'),('Accumulator after','r′',v.big(out),'res')])
        return str(before),op,str(out),html
    if algo=='Vernam':
        if stage==0:return ct,'Load the original pad; never generate another one during decryption.',key['pad'].upper(),v.columns([(f'{a:02X}',f'{b:02X}') for a,b in zip(c['data'],c['pad'])],['cipher','original pad'])
        i=step-1;a,b,out=c['data'][i],c['pad'][i],c['out'][i];op=f'Byte {step}: ciphertext XOR original pad recovers the message byte.'
        return f'{a:02X} ⊕ {b:02X}',op,f'{out:02X}',v.lead(op)+v.bits8(a,'cipher')+v.bits8(b,'⊕ pad')+v.bits8(out,'= plaintext',prev=a)+v.legend(True)+v.formula(f'{a:02X} ⊕ {b:02X} = <b>{out:02X}</b>')+v.columns([(f'{a:02X}',f'{b:02X}',f'{d:02X}') for a,b,d in zip(c['data'],c['pad'],c['out'])],['cipher','pad','plain'],cur=i,reveal=i)
    if algo in ('Monoalphabetic','Affine','Vigenère'):
        if stage==0:
            if algo=='Monoalphabetic':return key['keyword'],'Invert the keyword alphabet: find ciphertext below and read plaintext above.',c['alphabet'],v.alphabet_map([c['alphabet'],cl.A],['cipher','plain'])
            if algo=='Affine':return str(key),'Find the inverse of a modulo 26, then subtract b and multiply by a⁻¹.',str(c['inverse']),v.eq_table([('Multiplier','a',key['a'],''),('Shift','b',key['b'],''),('Inverse','a⁻¹',c['inverse'],'res')])
            return key['keyword'],'Repeat the original keyword over ciphertext letters.',' '.join(c['stream']),v.columns(list(zip(ct,c['stream'])),['cipher','key'])
        if not c['idx']:return ct,'There are no English letters to substitute.',result,text_table('Unchanged characters',result)
        p=c['idx'][step-1];ch=ct[p];y=cl.A.index(ch)
        if algo=='Monoalphabetic':
            index=c['alphabet'].index(ch);op='Find the ciphertext letter in the key alphabet and read its original alphabet position.';table=v.alphabet_map([c['alphabet'],cl.A],['cipher','plain'],hi=index);formula=f'{ch} → <b>{cl.A[index]}</b>'
        elif algo=='Affine':
            x=c['inverse']*(y-key['b'])%26;op='Undo the shift, then multiply by the modular inverse.';table='';formula=f'{c["inverse"]} × ({y} − {key["b"]}) mod 26 = <b>{x}</b> → <b>{cl.A[x]}</b>'
        else:
            k=cl.A.index(c['stream'][p]);x=(y-k)%26;op='Subtract the key-letter shift instead of adding it.';table=v.alphabet_map([cl.A,cl.A[k:]+cl.A[:k]],['plain','cipher'],hi=x);formula=f'{ch} ({y}) − {c["stream"][p]} ({k}) mod 26 = <b>{x}</b> → <b>{cl.A[x]}</b>'
        return ch,op,result[p],v.lead(op)+table+v.formula(formula)+v.columns(list(zip(ct,result)),['cipher','plain'],cur=p,reveal=p,skip={i for i,ch in enumerate(ct) if ch not in cl.A})
    if algo=='Hill':
        if stage==0:return str(key['K']),'Compute K⁻¹ modulo 26; decryption uses this inverse matrix.',str(c['inverse']),v.lead('Invert the original key matrix modulo 26.')+f'<div class="matrow">K = {v.mat(key["K"])} K⁻¹ = {v.mat(c["inverse"])}</div>'+v.eq_table([('Determinant','det K',cl.hill_det(key['K']),''),('Inverse determinant','det⁻¹',pow(cl.hill_det(key['K']),-1,26),'res')])
        if stage==1:return ct,'Read ciphertext letters as pairs and turn letters into numbers A=0…Z=25.',' '.join(c['pairs']),v.columns([(p,f'{cl.A.index(p[0])},{cl.A.index(p[1])}') for p in c['pairs']],['cipher','numbers'],per_line=12)
        pair=c['pairs'][step-1];x,y=map(cl.A.index,pair);matrix=c['inverse'];raw=[matrix[0][0]*x+matrix[0][1]*y,matrix[1][0]*x+matrix[1][1]*y];out=cl.hill_apply(matrix,pair)
        op='Multiply the ciphertext vector by K⁻¹, then reduce each result modulo 26.'
        html=v.lead(op)+f'<div class="matrow">{v.mat(matrix)} × {v.mat([[x],[y]])} = {v.mat([[raw[0]],[raw[1]]])} mod 26 = {v.mat([[raw[0]%26],[raw[1]%26]])}</div>'+v.formula(f'{pair} → <b>{out}</b>')+v.columns([(p,cl.hill_apply(matrix,p)) for p in c['pairs']],['cipher','plain'],cur=step-1,reveal=step-1,per_line=12)
        return pair,op,out,html
    if algo=='Playfair':
        if stage==0:return key['keyword'],'Rebuild the same 5×5 square; I and J share a cell.',c['square'],v.pf_square(c['square'])
        if stage==1:return ct,'Split ciphertext into pairs without inserting new fillers.',' '.join(c['pairs']),v.columns([(p,) for p in c['pairs']],['cipher pair'],per_line=12)
        pair=c['pairs'][step-1];out,rule=c['recovered'][step-1];op={'row':'Same row: move each letter one cell LEFT, wrapping around.','column':'Same column: move each letter one cell UP, wrapping around.','rectangle':'Rectangle: use the other corner in the same row.'}[rule]
        return pair,op,out,v.lead(op)+v.pf_square(c['square'],src=pair,dst=out)+v.formula(f'{pair} → <b>{out}</b>')+v.columns([(p,o) for p,(o,_) in zip(c['pairs'],c['recovered'])],['cipher','plain'],cur=step-1,reveal=step-1,per_line=12)
    if algo=='Rail Fence':
        depth=key['depth']
        if stage==0:
            counts=[c['pattern'].count(r) for r in range(depth)]
            return ct,'Reconstruct the zigzag path and count the characters on each rail.',str(counts),v.rail_grid('·'*len(ct),c['pattern'],depth)+v.eq_table([(f'Rail {i+1}','characters',n,'') for i,n in enumerate(counts)])
        restored=['·']*len(ct)
        for j in range(step):restored[c['order'][j]]=ct[j]
        pos=c['order'][step-1];op=f'Put ciphertext character {step} back on rail {c["pattern"][pos]+1}, position {pos+1}.'
        return ct[step-1],op,f'position {pos+1}',v.lead(op)+v.rail_grid(''.join(restored),c['pattern'],depth,cur=pos)+v.columns(list(zip(ct)),['cipher'],cur=step-1)
    if stage==0:
        rows=[(f'Column labeled {i+1}',f'original column {col+1}',escape(c['columns'][col]),'') for i,col in enumerate(c['order'])]
        return ct,'Count the rows and split ciphertext into columns in numeric-key order.',str(c['rows']),v.eq_table(rows)
    col=c['order'][step-1];filled=set(c['order'][:step]);grid=[''.join(c['columns'][j][r] if j in filled else '·' for j in range(len(key['key']))) for r in range(c['rows'])];op=f'Restore column labeled {step} at original position {col+1}. Then read rows left to right.'
    return c['columns'][col],op,'\n'.join(grid),v.lead(op)+v.row_grid_html({'key':key['key'],'rows':grid,'text':result},read=filled,cur=col)


def parts(m):
    if m['algo']=='DES':return len(m['ct'])//16
    if m['algo']=='RSA':return len(m['chunks'])
    return 1


def make(stages,loop,part='',step='Step'):
    return dict(stages=[f'{i+1} · {s}' for i,s in enumerate(stages)],loop=loop,final=len(stages)-1,parts=parts,part=part,step=step,ctx=context)

DECRYPT_ALGOS={
 'DES':make(['Cipher blocks','Initial permutation','Reverse-key rounds','Final permutation','Undo CBC','Remove padding & decode'],2,'Block','Round'),
 'RSA':make(['Ciphertext integer','Private key','cᵈ mod n','Decode plaintext'],2,'Chunk','Exponent bit'),
 'Vernam':make(['Original pad','XOR again','Decode UTF-8'],1,step='Byte'),
 'Monoalphabetic':make(['Inverse alphabet','Reverse substitution','Recovered plaintext'],1,step='Letter'),
 'Affine':make(['Inverse multiplier','Undo affine transform','Recovered plaintext'],1,step='Letter'),
 'Vigenère':make(['Original key stream','Subtract key shifts','Recovered plaintext'],1,step='Letter'),
 'Hill':make(['Inverse matrix','Ciphertext pairs','Multiply by K⁻¹','Recovered plaintext'],2,step='Pair'),
 'Playfair':make(['Key square','Ciphertext pairs','Move left / up','Recovered plaintext'],2,step='Pair'),
 'Rail Fence':make(['Rebuild rail path','Restore rail characters','Read zigzag'],1,step='Character'),
 'Row Transposition':make(['Split columns','Restore key order','Read rows'],1,step='Column'),
}
