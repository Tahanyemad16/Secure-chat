"""Secure Chat with Eng. Hind — select a cipher and explore its actual steps."""
import base64
import importlib
import html
import os
import time
from pathlib import Path
import streamlit as st
import des
import rsa
import bot
import classical as cl
from views import ALGOS, CSS, eq_table, hx, short, pipe_html
import ui_theme

ASSETS = Path(__file__).parent / "assets"
HIND_AVATAR = str(ASSETS / "hind_avatar.png")
HIND_AVATAR_B64 = base64.b64encode((ASSETS / "hind_avatar.png").read_bytes()).decode()
HIND_HERO_B64 = base64.b64encode((ASSETS / "hind_hero.png").read_bytes()).decode()
st.set_page_config(page_title="Secure Chat · Cryptography Visualizer", layout="wide")
if "stage" not in st.session_state:
    st.session_state.update(stage="connect", messages=[], anim=None, sel=None, algo="DES")
s = st.session_state
s.setdefault("anim", None)
s.setdefault("dark_mode", False)
# Load styles independently of Markdown and refresh the theme module on a rerun.
# Streamlit can keep an imported helper from an earlier run while app.py changes.
st.html(CSS)
st.html(importlib.reload(ui_theme).theme_css(s.dark_mode))
LETTERS_ONLY = {"Playfair", "Hill"}
GROUPS = {}
for _name, _info in ALGOS.items():
    GROUPS.setdefault(_info["group"], []).append(_name)
GROUP_HINT = {"Modern": "block & public key", "Substitution": "replace letters", "Transposition": "reorder letters"}

HANDSHAKE = [
    ("Both sides create RSA key pairs", "Two large primes p, q give n = p·q. The public key (e, n) is shared, d stays private.",
     lambda w: f"Hind: n = {short(hex(s.pub[1]), w)}<br>Student: n = {short(hex(s.spub[1]), w)}"),
    ("Student picks a random DES key", "8 random bytes. Every message sent with DES uses this key.",
     lambda w: f"DES key = {hx(int.from_bytes(s.student_key, 'big'), 64)}"),
    ("Student encrypts it with Hind's public key", "c = key<sup>e</sup> mod n. Anyone can see c, but only Hind's d can reverse it.",
     lambda w: f"c = {short(hex(s.enc_key), w + 8)}"),
    ("Hind decrypts it with her private key", "key = c<sup>d</sup> mod n. Both sides now share the DES key without ever sending it in plain text.",
     lambda w: f"DES key = {hx(int.from_bytes(s.hind_key, 'big'), 64)}"),
]

def stepper_html(done, working=False):
    output = '<div class="stepper">'
    for i, (title, desc, value) in enumerate(HANDSHAKE):
        cls = "done" if i < done else "active" if i == done and working else "todo"
        num = "✓" if i < done else str(i + 1)
        val = f"<code>{value(12)}</code>" if i < done else ""
        output += f'<div class="st4 {cls}"><div class="n">{num}</div><div class="tt">{title}</div><div class="ds">{desc}</div>{val}</div>'
    return output + '</div>'

def handshake_html():
    return ''.join(f'<div class="hs"><div class="n">✓</div><div><div class="tt">{title}</div><div class="ds">{desc}</div><code>{value(22)}</code></div></div>' for title,desc,value in HANDSHAKE)

def run_handshake(box):
    box.markdown(stepper_html(0, True), unsafe_allow_html=True)
    s.pub, s.priv, s.details = rsa.generate_keys(1024)
    s.spub, s.spriv, _ = rsa.generate_keys(1024)
    time.sleep(0.6)
    box.markdown(stepper_html(1, True), unsafe_allow_html=True)
    s.student_key = os.urandom(8)
    time.sleep(1)
    box.markdown(stepper_html(2, True), unsafe_allow_html=True)
    s.enc_key = rsa.encrypt(int.from_bytes(s.student_key, 'big'), s.pub)
    time.sleep(1)
    box.markdown(stepper_html(3, True), unsafe_allow_html=True)
    s.hind_key = rsa.decrypt(s.enc_key, s.priv).to_bytes(8, 'big')
    time.sleep(1)
    box.markdown(stepper_html(4), unsafe_allow_html=True)
    time.sleep(1.2)

def encrypt(sender, text, algo, key):
    """Encrypts on the sender side and decrypts on the receiver side.
    Returns the message dict; m["received"] is what the receiver reads after decrypting."""
    m = {"sender": sender, "algo": algo, "text": text, "key": key}
    if algo == "DES":
        k_send, k_recv = (s.student_key, s.hind_key) if sender == "student" else (s.hind_key, s.student_key)
        iv, ct = des.encrypt_message(text, k_send)
        m.update(key={"k": k_send.hex()}, iv=iv.hex().upper(), ct=ct.hex().upper(),
                 received=des.decrypt_message(iv, ct, k_recv))
    elif algo == "RSA":
        (e, n), (d, _) = (s.pub, s.priv) if sender == "student" else (s.spub, s.spriv)  # RECEIVER's keys
        chunks = rsa.encrypt_text(text, (e, n))
        m.update(key={"e": e, "n": n, "d": d}, chunks=chunks, ct=" ".join(f"{c:X}" for c in chunks),
                 received=rsa.decrypt_text(chunks, (d, n)))
    elif algo == "Monoalphabetic":
        ct = cl.mono_encrypt(text, key["keyword"])
        m.update(ct=ct, received=cl.mono_decrypt(ct, key["keyword"]))
    elif algo == "Affine":
        ct = cl.affine_encrypt(text, key["a"], key["b"])
        m.update(ct=ct, received=cl.affine_decrypt(ct, key["a"], key["b"]))
    elif algo == "Vigenère":
        ct = cl.vigenere(text, key["keyword"])
        m.update(ct=ct, received=cl.vigenere(ct, key["keyword"], decrypt=True))
    elif algo == "Vernam":
        data = text.encode("utf-8")
        pad = os.urandom(len(data))  # a fresh random key for every message
        ct = cl.vernam(data, pad)
        m.update(key={"pad": pad.hex()}, ct=ct.hex(" ").upper(), received=cl.vernam(ct, pad).decode("utf-8"))
    elif algo == "Rail Fence":
        ct = cl.rail_encrypt(text, key["depth"])
        m.update(ct=ct, received=cl.rail_decrypt(ct, key["depth"]))
    elif algo == "Row Transposition":
        ct = cl.row_encrypt(text, key["key"])
        m.update(ct=ct, received=cl.row_decrypt(ct, key["key"]))
    elif algo == "Playfair":
        ct = cl.playfair_encrypt(text, key["keyword"])
        m.update(ct=ct, received=cl.playfair_decrypt(ct, key["keyword"]))
    elif algo == "Hill":
        ct = cl.hill_encrypt(text, key["K"])
        m.update(ct=ct, received=cl.hill_decrypt(ct, key["K"]))
    s.messages.append(m)
    return m


def key_controls(algo):
    """Key input for the chosen algorithm. Returns (key, error)."""
    if algo == "DES":
        st.markdown('<div class="algo-note">Key: the DES key both sides got from the RSA key exchange at the start.</div>', unsafe_allow_html=True)
        return {}, None
    if algo == "RSA":
        st.markdown('<div class="algo-note">Key: the receiver\'s RSA public key (Hind\'s for your messages, yours for her replies).</div>', unsafe_allow_html=True)
        return {}, None
    if algo == "Vernam":
        st.markdown('<div class="algo-note">Key: generated randomly for every message, as long as the message.</div>', unsafe_allow_html=True)
        return {}, None
    if algo in ("Monoalphabetic", "Vigenère", "Playfair"):
        default = {"Monoalphabetic": "ZEBRAS", "Vigenère": "DECEPTIVE", "Playfair": "MONARCHY"}[algo]
        kw = st.text_input("Keyword", default, key=f"kw_{algo}")
        return {"keyword": kw}, None if cl.letters_only(kw) else "The keyword needs at least one letter."
    if algo == "Affine":
        c1, c2 = st.columns(2)
        a = c1.selectbox("a (no common factor with 26)", cl.VALID_A, index=cl.VALID_A.index(5), key="aff_a")
        b = c2.number_input("b", 0, 25, 8, key="aff_b")
        return {"a": a, "b": int(b)}, None
    if algo == "Rail Fence":
        return {"depth": st.slider("Number of rails", 2, 6, 3, key="rail_depth")}, None
    if algo == "Row Transposition":
        k = st.text_input("Key (each digit 1…n once)", "4312567", key="row_key").strip()
        return {"key": k}, None if cl.row_key_ok(k) and len(k) >= 2 else "Use each digit from 1 to n exactly once, e.g. 4312567."
    if algo == "Hill":
        raw = st.text_input("Key matrix a b c d  →  [[a, b], [c, d]]", "3 3 2 5", key="hill_key")
        try:
            a, b, c, d = (int(v) % 26 for v in raw.replace(",", " ").split())
            K = [[a, b], [c, d]]
            return {"K": K}, None if cl.hill_key_ok(K) else "This matrix has no inverse mod 26 (its determinant shares a factor with 26)."
        except ValueError:
            return {"K": [[3, 3], [2, 5]]}, "Enter exactly 4 whole numbers."
    return {}, None



def show_message(i, animate=True):
    s.sel = i
    s.pop('animation_frame', None)
    s.anim = 'msg' if animate else None

def publish_ciphertext(index):
    """Return the already computed ciphertext as Hind's reply, once only."""
    if index is None or index >= len(s.messages):
        return
    message=s.messages[index]
    if message['sender']!='student' or message.get('result_published'):
        return
    message['result_published']=True
    s.messages.append(dict(sender='hind',kind='encryption_result',source_index=index,
                           algo=message['algo'],ct=message['ct']))

@st.fragment(run_every=0.3)
def animated_view(algo, ctx):
    info = ALGOS[algo]
    frames = []
    for stage in range(len(info['stages'])):
        count = ctx['n_steps'] if stage == info['loop'] else 1
        stride = max(1, (count + 19) // 20)
        steps = list(range(1, count + 1, stride))
        if steps[-1] != count:
            steps.append(count)
        for step in steps:
            frames.extend([(stage, step)] * (1 if stage == info['loop'] else 3))
    frame = s.get('animation_frame', 0)
    if frame >= len(frames):
        publish_ciphertext(s.sel)
        s.anim = None
        s.pop('animation_frame', None)
        st.rerun()
    stage, step = frames[frame]
    st.progress((frame + 1) / len(frames), text=f"{algo} · {info['stages'][stage]}")
    st.markdown(pipe_html(info['stages'], stage) + info['view'](ctx, stage, step), unsafe_allow_html=True)
    s.animation_frame = frame + 1

def hero(title, text, small=False):
    st.markdown(f'<div class="hero{" small" if small else ""}"><div class="art"><img src="data:image/png;base64,{HIND_HERO_B64}" alt="Eng. Hind"></div><div class="hero-heading">{title}</div><p>{text}</p></div>', unsafe_allow_html=True)

def pick(group):
    chosen = s[f'pick_{group}']
    if chosen is None:
        s[f'pick_{group}'] = s.algo
        return
    s.algo = chosen
    for g in GROUPS:
        if g != group:
            s[f'pick_{g}'] = None

def algo_picker():
    for g,names in GROUPS.items():
        if f'pick_{g}' not in s:
            s[f'pick_{g}'] = s.algo if s.algo in names else None
        st.markdown(f'<div class="grp"><b>{g}</b>{GROUP_HINT[g]}</div>', unsafe_allow_html=True)
        st.pills(g, names, key=f'pick_{g}', on_change=pick, args=(g,), label_visibility='collapsed')
    return s.algo

def composer():
    # Keep the existing grouped pills, with controls tucked away until needed.
    with st.container(key='chat_tools'):
        a,b=st.columns([3,2],vertical_alignment='center')
        with a.popover(f'Algorithm · {s.algo}',width='stretch'):
            algo_picker()
        with b.popover('Key settings',width='stretch'):
            key,err=key_controls(s.algo)
        st.caption(ALGOS[s.algo]['note'])
        if s.algo in LETTERS_ONLY:
            st.caption('English letters only; spaces and punctuation are removed, and padding may be added.')
        if err:
            st.error(err)
        s.composer_config=(s.algo,key,err)

def message_input():
    algo,key,err=s.composer_config
    prompt=st.chat_input(f'Type your message to Eng. Hind · {algo}',disabled=bool(err),key='message_input')
    if prompt:
        if s.anim=='msg':
            publish_ciphertext(s.sel)
        encrypt('student',prompt,algo,key)
        show_message(len(s.messages)-1)
        st.rerun()


def chat_history(height):
    st.markdown('<div class="section-label">Conversation</div>', unsafe_allow_html=True)
    spy = st.toggle('Show intercepted ciphertext', key='spy', help='Switch between the readable conversation and the encrypted data sent over the network.')
    with st.container(height=height, border=False, key='message_history'):
        for i,m in enumerate(s.messages):
            if m.get('kind')=='encryption_result':
                with st.container(key=f'encrypted_reply_{i}'):
                    st.markdown(
                        f'<div class="encrypted-result-header"><img src="data:image/png;base64,{HIND_AVATAR_B64}" alt="Eng. Hind">'
                        f'<div><div class="encrypted-result-name">Eng. Hind</div>'
                        f'<div class="encrypted-result-subtitle">Encrypted message · {html.escape(m["algo"])}</div></div></div>'
                        f'<div class="encrypted-result-value">{html.escape(m["ct"]) or "(empty ciphertext)"}</div>',
                        unsafe_allow_html=True)
                    if st.button('Show encryption steps',key=f'show_{i}'):
                        show_message(m['source_index']);st.rerun()
                continue
            is_student = m['sender']=='student'
            with st.chat_message('user' if is_student else 'assistant',avatar=None if is_student else HIND_AVATAR):
                marker=('from-student' if is_student else 'from-hind')+(' sel' if i==s.sel else '')
                st.markdown(f'<span class="{marker}"></span><span class="tag">{m["algo"]}</span>',unsafe_allow_html=True)
                if spy:
                    st.markdown(f'<div class="spy">{m["ct"] or "(empty)"}</div>',unsafe_allow_html=True)
                else:
                    st.write(m['text'])
                    if m['received']!=m['text']:
                        st.markdown(f'<div class="recv">received as: {html.escape(m["received"]) or "(no letters)"}</div>',unsafe_allow_html=True)

def test_vector():
    with st.expander('Verify DES with the standard test vector'):
        c1,c2=st.columns(2)
        block_hex=c1.text_input('Plaintext (16 hex)','0123456789ABCDEF')
        key_hex=c2.text_input('Key (16 hex)','133457799BBCDFF1')
        try:
            assert len(block_hex)==16 and len(key_hex)==16
            ct=des.des_block(int(block_hex,16),int(key_hex,16))
            back=des.des_block(ct,int(key_hex,16),decrypt=True)
            st.markdown(eq_table([('Ciphertext','C',hx(ct,64),'res'),('Decrypted back','P',hx(back,64),'')]),unsafe_allow_html=True)
            if block_hex.upper()=='0123456789ABCDEF' and key_hex.upper()=='133457799BBCDFF1':
                good=f'{ct:016X}'=='85E813540F0AB405'
                st.markdown(f'<div class="check{"" if good else " bad"}">{"✓ Matches" if good else "✗ Does not match"} the expected value 85E8 1354 0F0A B405</div>',unsafe_allow_html=True)
        except (ValueError,AssertionError):
            st.error('Both values must be exactly 16 hex characters')

def live_view():
    m=s.messages[s.sel];info=ALGOS[m['algo']]
    direction='Student → Eng. Hind' if m['sender']=='student' else 'Eng. Hind → Student'
    t1,t2=st.columns([6,1],vertical_alignment='center')
    t1.markdown(f'<div class="title">Live view · <b>{m["algo"]}</b> · {direction}</div>',unsafe_allow_html=True)
    if t2.button('Close',type='tertiary',width='stretch'):
        if s.anim=='msg':publish_ciphertext(s.sel)
        s.anim=None;s.sel=None;st.rerun()
    st.markdown(f'<div class="quote">“{html.escape(short(m["text"],100))}”</div>',unsafe_allow_html=True)
    n_parts=info['parts'](m);b=0
    if n_parts>1:
        b=st.radio('Part',range(n_parts),key=f'part_{s.sel}',horizontal=True,label_visibility='collapsed',format_func=lambda i:f"{info['part']} {i+1}")
    ctx=info['ctx'](m,b)
    if s.anim=='msg':
        if st.button('Skip animation',key='skip_animation'):
            publish_ciphertext(s.sel)
            s.anim=None;s.pop('animation_frame',None);st.rerun()
        animated_view(m['algo'],ctx)
        return
    area=st.empty()
    with area.container():
        stages=info['stages']
        name=st.segmented_control('Step',stages,default=stages[info['final']],key=f'stage_{s.sel}',label_visibility='collapsed') or stages[0]
        i=stages.index(name);step=1
        if i==info['loop'] and ctx['n_steps']>1:
            step=st.slider(info['step'],1,ctx['n_steps'],value=ctx['n_steps'],key=f'step_{s.sel}_{b}')
        st.markdown(info['view'](ctx,i,step),unsafe_allow_html=True)
        if st.button('Replay animation',type='tertiary'):
            s.pop('animation_frame',None);s.anim='msg';st.rerun()
        if m['algo']=='DES':test_vector()

connected=s.stage=='chat'
with st.container(key='session_header'):
    h1,h2,h3,h4=st.columns([7,2.5,2,1.6],vertical_alignment='center')
    with h4:
        st.toggle('Dark mode',key='dark_mode')
    h1.markdown(f'<div class="hdr"><span class="name">Secure chat with Eng. Hind</span><span class="status {"on" if connected else ""}">{"Connected, DES key shared" if connected else "Not connected"}</span></div>',unsafe_allow_html=True)
    if connected:
        with h2.popover('Key exchange (RSA)',width='stretch'):
            st.markdown(handshake_html(),unsafe_allow_html=True)
        if h3.button('New session',width='stretch'):
            dark_mode=s.dark_mode;st.session_state.clear();st.session_state.dark_mode=dark_mode;st.rerun()
if not connected:
    _,mid,_=st.columns([1,2.6,1])
    with mid:
        hero("Hi, I'm <em>Eng. Hind</em>","I'll help you understand the algorithms from our course and encrypt your messages with them, step by step. First we need a secure connection, so nobody on the network can read our chat.")
        box=st.empty()
        if s.anim=='handshake':
            s.anim=None;run_handshake(box);s.stage='chat';st.rerun()
        with box.container():
            _,bc,_=st.columns([1,1.2,1])
            if bc.button('Start secure connection',type='primary',width='stretch'):
                s.anim='handshake';st.rerun()
            st.markdown(stepper_html(0),unsafe_allow_html=True)
elif s.sel is None:
    # The conversation is the main workspace until a message opens its live view.
    with st.container(key='full_chat'):
        if s.messages:
            chat_history(500)
        else:
            hero("We're connected. <em>What shall we encrypt?</em>",
                 "Pick an algorithm, send me a message, and I'll show you exactly how it gets encrypted.",small=True)
        with st.container(key='chat_composer'):
            composer()
            message_input()
else:
    with st.container(key='conversation_workspace'):
        left,right=st.columns([1,1],gap='large')
        with left:
            with st.container(key='chat_panel'):
                chat_history(500)
                with st.container(key='chat_composer'):
                    composer()
                    message_input()
        with right:
            with st.container(height=650,border=False,key='encryption_panel'):
                live_view()
