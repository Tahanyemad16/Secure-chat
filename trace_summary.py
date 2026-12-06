"""Readable stage summaries derived from saved messages and deterministic traces."""
from algorithms import classical as cl
from views import ALGOS


def frames(info, ctx):
    return [(i, t) for i in range(len(info['stages']))
            for t in (range(1, ctx['n_steps'] + 1) if i == info['loop'] else [1])]


def summary(m, c, stage, step):
    algo=m['algo']; info=ALGOS[algo]; last=len(info['stages'])-1
    if stage == last:
        return m['ct'], 'Decrypt with the saved receiver configuration. Letter ciphers may normalize case or add padding.', m['received']
    if algo=='DES':
        h=lambda n:f'{n:016X}'
        if stage==0:return m['text'],'Encode as UTF-8 and add PKCS#7 padding; select this 8-byte block.', h(c['plain'])
        if stage==1:return f"Block {h(c['plain'])}\nPrevious ciphertext / IV {h(c['prev'])}",'XOR the block with the IV or preceding ciphertext block.',h(c['x'])
        if stage==2:return h(c['x']),'Apply the fixed initial permutation (IP).',h(c['ip'])
        if stage==3:
            left,right=c['states'][step-1]; nl,nr=c['states'][step]
            return f'L = {left:08X}\nR = {right:08X}',f'Round {step}: expand R, XOR with subkey, substitute, permute; L′ = R, R′ = L XOR f(R,K).',f'L′ = {nl:08X}\nR′ = {nr:08X}'
        return h(c['swapped']),'Swap the final halves and apply the final permutation (FP).',h(c['out'])
    if algo=='RSA':
        if stage==0:return c['chunk'].hex(' '),'Read the UTF-8 chunk as a big-endian integer.',str(c['mval'])
        if stage==1:return f"Receiver: {'Eng. Hind' if m['sender']=='student' else 'Student'}",'Use the receiver’s public exponent and modulus.',f"e = {c['e']}\nn = {c['n']:X}"
        if stage==2:
            before=1 if step==1 else c['steps'][step-2][1]; bit,result=c['steps'][step-1]
            return f'r = {before:X}',f'Exponent bit {bit}: square r modulo n'+('; multiply by m modulo n.' if bit=='1' else '.'),f'r = {result:X}'
        return f"m = {c['mval']:X}",'The final square-and-multiply result is the saved ciphertext chunk.',f"{c['c']:X}"
    if algo=='Vernam':
        if stage==0:return m['text'],'Encode UTF-8 and use the saved random one-time pad, one byte per message byte.',f"Message bytes: {c['data'].hex(' ')}\nPad: {c['key'].hex(' ')}"
        p,k=c['data'][step-1],c['key'][step-1]
        return f'Message byte {p:02X}\nPad byte {k:02X}',f'Byte {step}: XOR gives 1 where bits differ.',f'{c["ct"][step-1]:02X}'
    if algo in ('Monoalphabetic','Affine','Vigenère'):
        if stage==0:
            if algo=='Monoalphabetic':return c['kw'],'Remove keyword duplicates, then append unused alphabet letters.',c['alpha']
            if algo=='Affine':return str(m['key']),'Validate the multiplier and compute its modular inverse.',f"gcd(a,26) = 1\na⁻¹ = {c['a_inv']}"
            return c['kw'],'Repeat the keyword over letters; leave nonletters unchanged.',' '.join(c['stream'])
        if not c['idx']:return c['text'],'There are no English letters to substitute.',m['ct']
        p=c['idx'][step-1]; ch=c['text'][p]; x=cl.A.index(ch)
        operation={'Monoalphabetic':'Look up the letter in the saved cipher alphabet.', 'Affine':f"({c.get('a',0)} × {x} + {c.get('b',0)}) mod 26", 'Vigenère':f"Shift by the saved key letter {c.get('stream',[''])[p] if algo=='Vigenère' else ''}."}[algo]
        return f'{ch} (alphabet index {x})',operation,m['ct'][p]
    if algo=='Playfair':
        if stage==0:return c['kw'],'Build the 5×5 square; I and J share a cell.','\n'.join(c['sq'][i:i+5] for i in range(0,25,5))
        if stage==1:return m['text'],'Keep letters, replace J with I, split into pairs and insert fillers where required.',' '.join(p for p,_ in c['prep'])
        if not c['res']:return m['text'],'No English letter pairs to encrypt.',''
        pair,out,rule=c['res'][step-1]; return pair,f'Apply the {rule} rule in the saved key square.',out
    if algo=='Hill':
        if stage==0:return str(c['K']),'Compute determinant modulo 26 and verify that an inverse exists.',f"det = {c['det']}\nInverse = {c['inv']}"
        if stage==1:return m['text'],'Keep English letters, add X if needed and group into pairs.',' '.join(c['pairs'])
        if not c['pairs']:return m['text'],'No English letter pairs to encrypt.',''
        return c['pairs'][step-1],f"Multiply by {c['K']} modulo 26.",c['out'][step-1]
    if algo=='Rail Fence':
        if stage==0:return m['text'][step-1],f"Place character {step} on rail {c['pat'][step-1]+1} of {c['depth']}.",f"{m['text'][step-1]} → rail {c['pat'][step-1]+1}"
        return m['text'],'Read each rail from left to right, starting at the top.',m['ct']
    if stage==0:return m['text'],'Write rows under the numeric key; fill the last row with X.','\n'.join(c['rows'])
    col=c['order'][step-1]
    return '\n'.join(c['rows']),f'Read column {col+1}, labeled {step}, from top to bottom.',''.join(row[col] for row in c['rows'])
