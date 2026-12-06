"""
Step-by-step visualizations for every algorithm (HTML pieces drawn by app.py).

Each algorithm in ALGOS has:
  stages  - names of its steps
  loop    - index of the step that is animated item by item (rounds, letters, pairs…)
  final   - step shown when the animation ends
  ctx     - function(message, part) -> all values needed to draw it
  view    - function(ctx, stage_index, step) -> HTML
"""
import des
import rsa
import classical as cl
from classical import A

# ======================================================================
# Styling
# ======================================================================
CSS = """
<style>
/* Light theme. Colours come from Eng. Hind herself: pink (hijab) is the highlight, indigo (skirt) is the ink.
   pink   = the item being worked on right now      indigo = bits that are 1, the student's messages
   green  = the result                              amber  = bits that changed in this step */
:root { --bg:#F7F7FB; --panel:#FFFFFF; --panel2:#F1F0FA; --zero:#E6E5F0;
        --hair:#E4E3EE; --hair2:#CFCDE0; --raise:#FAFAFE;
        --text:#1E1B4B; --muted:#4A4870; --soft:#686582;
        --accent:#DB2777; --accent-bg:#FDE7F1; --indigo:#4F46E5; --indigo-bg:#EEF0FF;
        --ok:#059669; --ok-bg:#E3F8EF; --warn:#F59E0B; --bad:#DC2626; }
.block-container { padding: 56px 32px 32px; max-width: 100%; }
[data-testid="stHeader"] { background: transparent; }
.stAppDeployButton, [data-testid="stAppDeployButton"] { display: none; }
code { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace !important; }
.eq, .cols, .grid, .amap, .matrow, .formula, .cipher, .sbx, .bits8, .rbar { font-variant-numeric: tabular-nums; }

/* header */
.hdr { display:flex; align-items:baseline; gap:16px; }
.hdr .name { font-size:1.25rem; font-weight:600; color:var(--text); }
.status { font-size:.9rem; color:var(--soft); }
.status.on { color:var(--ok); }
.status.on::before { content:""; display:inline-block; width:8px; height:8px; border-radius:50%; background:var(--ok); margin-right:8px; vertical-align:middle; }

/* welcome screen: Eng. Hind in the middle */
.hero { text-align:center; margin-top:8px; }
.hero .art { width:240px; height:240px; margin:0 auto; border-radius:50%; background:var(--accent-bg); overflow:hidden;
             display:flex; align-items:flex-end; justify-content:center; }
.hero .art img { width:228px; display:block; }
.hero .hero-heading { font-size:2.1rem; font-weight:600; color:var(--text); margin:20px 0 8px; line-height:1.25; letter-spacing:-.01em; }
.hero .hero-heading em { font-style:normal; color:var(--accent); }
.hero.small .art { width:176px; height:176px; }
.hero.small .art img { width:168px; }
.hero.small .hero-heading { font-size:1.8rem; margin-top:12px; }
.hero.small p { margin-bottom:16px; }
.hero p { font-size:1.1rem; color:var(--muted); max-width:620px; margin:0 auto 24px; line-height:1.6; }

/* key exchange as 4 steps side by side */
.stepper { display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin:8px 0 16px; text-align:left; }
.st4 { background:var(--panel); border:1px solid var(--hair); border-radius:12px; padding:16px; }
.st4 .n { width:28px; height:28px; border-radius:50%; background:var(--panel2); color:var(--soft); display:flex;
          align-items:center; justify-content:center; font-size:.9rem; font-weight:600; margin-bottom:8px; }
.st4 .tt { font-weight:600; color:var(--text); font-size:1rem; line-height:1.35; }
.st4 .ds { font-size:.88rem; color:var(--muted); margin-top:4px; line-height:1.45; }
.st4 code { display:block; margin-top:8px; font-size:.8rem; color:var(--indigo); background:var(--indigo-bg); padding:4px 8px;
            border-radius:6px; word-break:normal; overflow-wrap:anywhere; }
.st4.done .n { background:var(--ok); color:#fff; }
.st4.active { border-color:var(--accent); box-shadow:0 0 0 3px var(--accent-bg); }
.st4.active .n { background:var(--accent); color:#fff; }
.st4.todo { opacity:.55; }

.title { font-size:.95rem; color:var(--soft); margin:0 0 12px; font-weight:500; }
.title b { color:var(--text); font-weight:600; }
.lead { color:var(--muted); font-size:1rem; margin:8px 0 12px; line-height:1.55; }
.lead b { color:var(--text); font-weight:600; }
.quote { font-size:1.15rem; color:var(--text); margin:0 0 12px; }

/* algorithm picker */
.grp { font-size:.9rem; color:var(--soft); padding-top:6px; }
.grp b { display:block; color:var(--text); font-weight:600; font-size:.95rem; }
.algo-card { border-left:3px solid var(--accent); background:var(--panel); border-radius:0 10px 10px 0; padding:12px 16px; margin:4px 0 12px; }
.algo-card .nm { font-weight:600; color:var(--text); font-size:1.05rem; }
.algo-card .nm span { font-weight:500; color:var(--accent); font-size:.85rem; margin-left:8px; }
.algo-card .ds { color:var(--muted); font-size:.95rem; line-height:1.5; margin-top:2px; }
.algo-note { font-size:.9rem; color:var(--soft); margin:-4px 0 8px; line-height:1.5; }
button[data-variant="pills"] { background:var(--panel); }
button[data-variant="pills"][data-selected="true"] { background:var(--accent); color:#fff; border-color:var(--accent); }
button[data-variant="pills"][data-selected="true"] p { color:#fff; }

/* chat bubbles: Eng. Hind in white, the student in indigo */
[data-testid="stChatMessage"] { border-radius:14px; padding:12px 16px; margin-bottom:8px; background:var(--panel); border:1px solid var(--hair); }
[data-testid="stChatMessage"]:has(.from-student) { background:var(--indigo); border-color:var(--indigo); }
[data-testid="stChatMessage"]:has(.from-student) p,
[data-testid="stChatMessage"]:has(.from-student) .stButton button { color:#fff; }
[data-testid="stChatMessage"]:has(.from-student) .tag,
[data-testid="stChatMessage"]:has(.from-student) .recv { color:rgba(255,255,255,.75); }
[data-testid="stChatMessage"]:has(.from-student) .spy { color:#FDE68A; }
[data-testid="stChatMessage"]:has(.sel) { box-shadow:0 0 0 3px var(--accent); }
.tag { font-family:ui-monospace,monospace; font-size:.8rem; color:var(--soft); }
.recv { font-size:.8rem; color:var(--soft); font-family:ui-monospace,monospace; word-break:break-all; }
.spy { font-family:ui-monospace,monospace; font-size:.85rem; color:#B45309; word-break:break-all; }

/* key exchange steps (detail list) */
.hs { display:flex; gap:16px; padding:16px; border:1px solid var(--hair); border-radius:12px; margin-bottom:8px; background:var(--panel); }
.hs .n { flex:0 0 28px; height:28px; border-radius:50%; background:var(--ok); color:#fff;
         display:flex; align-items:center; justify-content:center; font-size:.9rem; font-weight:600; }
.hs .tt { font-weight:600; color:var(--text); font-size:1rem; }
.hs .ds { font-size:.92rem; color:var(--muted); margin-top:4px; line-height:1.5; }
.hs code { font-size:.85rem; color:var(--indigo); background:transparent; word-break:break-all; }

/* pipeline bar (animation) */
.pipe { display:flex; gap:8px; margin:8px 0 16px; flex-wrap:wrap; }
.pp { flex:1; min-width:80px; text-align:center; font-size:.85rem; padding:8px 4px; border-radius:8px; border:1px solid var(--hair); color:var(--soft); background:var(--panel); }
.pp.done { color:var(--ok); background:var(--ok-bg); border-color:transparent; }
.pp.on { background:var(--accent); color:#fff; border-color:var(--accent); font-weight:600; }

/* bits */
.brow { display:flex; align-items:center; gap:12px; margin:4px 0; }
.bl { flex:0 0 128px; font-size:.85rem; color:var(--muted); text-align:right; }
.bits { flex:1; display:grid; grid-template-columns:repeat(32,1fr); gap:2px; }
.b { height:16px; border-radius:2px; background:var(--zero); }
.b.on { background:var(--indigo); }
.b.ch { outline:2px solid var(--warn); outline-offset:-1px; }
.bits8 { display:grid; grid-template-columns:repeat(8,36px); gap:4px; }
.bits8 .b { height:36px; display:flex; align-items:center; justify-content:center; font-family:ui-monospace,monospace; font-size:.95rem; color:var(--soft); }
.bits8 .b.on { color:#fff; font-weight:600; }
.legend { font-size:.82rem; color:var(--soft); margin:8px 0 0 140px; }
.legend i { display:inline-block; width:12px; height:12px; border-radius:2px; vertical-align:middle; margin:0 4px 0 12px; }

/* bytes */
.bytes { display:flex; flex-direction:column; gap:8px; }
.blk { display:flex; align-items:center; gap:4px; padding:4px; border-radius:8px; border:1px solid transparent; }
.blk.on { border-color:var(--accent); background:var(--accent-bg); }
.blk .lb { flex:0 0 80px; font-size:.85rem; color:var(--soft); }
.by { flex:1; text-align:center; background:var(--panel); border:1px solid var(--hair); border-radius:6px; padding:4px 0; min-width:0; }
.by .c { font-size:1.05rem; color:var(--text); }
.by .h { font-size:.78rem; color:var(--soft); font-family:ui-monospace,monospace; }
.by.pad { opacity:.5; border-style:dashed; }

/* equation table */
.eq { width:100%; border-collapse:collapse; margin:8px 0 12px; background:var(--panel); border-radius:10px; overflow:hidden; }
.eq td { padding:8px 12px; border-bottom:1px solid var(--hair); font-size:.98rem; vertical-align:middle; }
.eq td.s { color:var(--muted); width:36%; }
.eq td.o { color:var(--soft); width:18%; white-space:nowrap; }
.eq td.v { font-family:ui-monospace,monospace; color:var(--text); word-break:break-all; }
.eq tr.res td { background:var(--ok-bg); }
.eq tr.res td.v { color:var(--ok); font-weight:600; }
.eq tr.on td { background:var(--accent-bg); }
.eq tr.on td.v { color:var(--accent); font-weight:600; }
.eq tr.fut td { opacity:.3; }

/* progress, S-boxes */
.rbar { display:grid; gap:4px; margin:4px 0 12px; }
.rbar div { height:28px; border-radius:4px; background:var(--panel); border:1px solid var(--hair);
            font-size:.8rem; color:var(--soft); display:flex; align-items:center; justify-content:center; }
.rbar div.past { color:var(--ok); background:var(--ok-bg); border-color:transparent; }
.rbar div.on { background:var(--accent); color:#fff; font-weight:600; border-color:var(--accent); }
.sbx { display:grid; grid-template-columns:repeat(8,1fr); gap:4px; margin:4px 0 12px; }
.sbx div { background:var(--panel); border:1px solid var(--hair); border-radius:6px; padding:4px; text-align:center;
           font-family:ui-monospace,monospace; font-size:.8rem; color:var(--soft); line-height:1.4; }
.sbx div b { color:var(--accent); font-size:1rem; font-weight:600; }

/* letter columns (classical ciphers): input row in ink, middle rows muted, output row in green */
.cols { display:grid; gap:4px; margin:8px 0 4px; }
.colgroup { margin-bottom:12px; }
.cu { display:flex; flex-direction:column; gap:4px; }
.cu span { min-width:0; height:36px; padding:0 2px; display:flex; align-items:center; justify-content:center; background:var(--panel);
           border:1px solid var(--hair); border-radius:6px; font-family:ui-monospace,monospace; font-size:1.05rem; color:var(--text); }
.cu span + span { color:var(--muted); }
.cu span + span:last-child { color:var(--ok); font-weight:600; }
.cu.on span { border-color:var(--accent); background:var(--accent-bg); }
.cu.skip span { opacity:.35; }
.cu.lab span, .cu.lab span + span:last-child { background:transparent; border:none; color:var(--soft); font-family:inherit; font-weight:400; font-size:.82rem; justify-content:flex-end; min-width:76px; }
.formula { font-family:ui-monospace,monospace; font-size:1.2rem; color:var(--text); padding:12px 16px; border:1px solid var(--hair);
           border-radius:12px; margin:8px 0 16px; background:var(--panel); line-height:1.6; }
.formula b { color:var(--accent); font-weight:600; }
.formula small { font-size:.85rem; color:var(--soft); }

/* alphabet map */
.amap { display:grid; gap:4px; margin:8px 0 16px; }
.amap span { height:32px; display:flex; align-items:center; justify-content:center; border-radius:4px; background:var(--panel);
             border:1px solid var(--hair); font-family:ui-monospace,monospace; font-size:.95rem; color:var(--text); }
.amap span.l { background:transparent; border:none; color:var(--soft); font-family:inherit; font-size:.8rem; justify-content:flex-end; padding-right:8px; }
.amap span.kw { background:var(--indigo-bg); color:var(--indigo); font-weight:600; }
.amap span.on { background:var(--accent); color:#fff; font-weight:600; border-color:var(--accent); }

/* grids: rail fence, row transposition, playfair */
.gridwrap { overflow-x:auto; margin:8px 0 16px; padding-bottom:4px; }
.grid { display:grid; gap:4px; }
.grid span { min-width:0; height:36px; display:flex; align-items:center; justify-content:center; border-radius:6px; background:var(--panel);
             border:1px solid var(--hair); font-family:ui-monospace,monospace; font-size:1.05rem; color:var(--text); }
.grid span.e { background:transparent; border-color:rgba(30,27,75,.05); color:transparent; }
.grid span.h { background:transparent; border:none; color:var(--soft); font-weight:600; }
.grid span.l { background:transparent; border:none; color:var(--soft); font-family:inherit; font-size:.8rem; }
.grid span.past { background:var(--panel2); color:var(--muted); }
.grid span.on { background:var(--accent); color:#fff; font-weight:600; border-color:var(--accent); }
.grid span.dim { opacity:.45; border-style:dashed; }
.grid span.kw { background:var(--indigo-bg); color:var(--indigo); font-weight:600; }
.grid span.src { background:var(--accent); color:#fff; font-weight:600; border-color:var(--accent); }
.grid span.dst { background:var(--ok); color:#fff; font-weight:600; border-color:var(--ok); }
.sq { grid-template-columns:repeat(5,52px); }
.sq span { height:52px; font-size:1.35rem; }

/* matrices (Hill) */
.matrow { display:flex; align-items:center; gap:16px; flex-wrap:wrap; margin:8px 0 16px; font-family:ui-monospace,monospace; font-size:1.15rem; color:var(--text); }
.mat { border-left:2px solid var(--muted); border-right:2px solid var(--muted); border-radius:8px; padding:4px 8px; border-collapse:separate; }
.mat td { padding:4px 12px; text-align:center; color:var(--text); font-family:ui-monospace,monospace; font-size:1.15rem; }

.cipher { font-family:ui-monospace,monospace; font-size:.92rem; word-break:break-all; color:var(--soft); }
.cipher span.on { color:var(--accent); font-weight:600; }
.check { color:var(--ok); font-size:1rem; font-weight:500; margin:4px 0; }
.check.bad { color:var(--bad); }
.hint { color:var(--muted); font-size:1rem; border:1px solid var(--hair); background:var(--panel); border-radius:12px; padding:16px; line-height:1.6; }
.stButton button[kind="primary"] { color:#fff; font-weight:600; font-size:1.05rem; }
</style>
"""


# ======================================================================
# Shared helpers
# ======================================================================
def short(text, n=24):
    return text if len(text) <= n else text[:n] + "…"


def hx(value, nbits):
    """Hex grouped in 4s: 0123 4567 89AB CDEF"""
    h = f"{value:0{nbits // 4}X}"
    return " ".join(h[i:i + 4] for i in range(0, len(h), 4))


def big(value):
    """A large number shortened to its first/last digits, plus its size."""
    h = f"{value:X}"
    return (h if len(h) <= 40 else f"{h[:20]}…{h[-12:]}") + f"  ({value.bit_length()} bits)"


def char(c):
    """A byte as a printable character, '·' otherwise."""
    return chr(c) if 32 <= c < 127 else "·"


def vis(ch):
    """Make spaces visible inside letter cells."""
    return "␣" if ch == " " else ch


def lead(text):
    return f'<div class="lead">{text}</div>'


def formula(text):
    return f'<div class="formula">{text}</div>'


def check(ok, good, bad="✗ Does not match"):
    return f'<div class="check{"" if ok else " bad"}">{"✓ " + good if ok else bad}</div>'


def bit_rows(value, nbits, labels, prev=None):
    """Bits as squares, 32 per row. Bits that differ from `prev` get an orange outline."""
    html = ""
    for r in range(nbits // 32):
        cells = ""
        for i in range(32):
            shift = nbits - 1 - (r * 32 + i)
            bit = (value >> shift) & 1
            cls = "b on" if bit else "b"
            if prev is not None and ((prev >> shift) & 1) != bit:
                cls += " ch"
            cells += f'<span class="{cls}"></span>'
        html += f'<div class="brow"><span class="bl">{labels[r]}</span><div class="bits">{cells}</div></div>'
    return html


def bits8(value, label, prev=None):
    cells = ""
    for i in range(8):
        bit = (value >> (7 - i)) & 1
        cls = "b on" if bit else "b"
        if prev is not None and ((prev >> (7 - i)) & 1) != bit:
            cls += " ch"
        cells += f'<span class="{cls}">{bit}</span>'
    return f'<div class="brow"><span class="bl">{label}</span><div class="bits8">{cells}</div></div>'


def legend(changed=False):
    html = '<div class="legend"><i style="background:var(--indigo)"></i>1<i style="background:var(--zero)"></i>0'
    if changed:
        html += '<i style="outline:2px solid var(--warn);outline-offset:-1px"></i>changed in this step'
    return html + "</div>"


def eq_table(rows):
    """rows: (description, operation, value, row_class)  row_class: '', 'res', 'on', 'fut'"""
    html = '<table class="eq">'
    for step, op, val, cls in rows:
        html += f'<tr class="{cls}"><td class="s">{step}</td><td class="o">{op}</td><td class="v">{val}</td></tr>'
    return html + "</table>"


def progress(n, current, labels=None):
    labels = labels or [str(i) for i in range(1, n + 1)]
    cells = "".join(f'<div class="{"on" if i == current else "past" if i < current else ""}">{labels[i - 1]}</div>'
                    for i in range(1, n + 1))
    return f'<div class="rbar" style="grid-template-columns:repeat({n},1fr)">{cells}</div>'


def byte_rows(data, per_row, selected=None, pad_from=None, label="Block"):
    html = '<div class="bytes">'
    for bi in range(0, len(data), per_row):
        cells = ""
        for j, byte in enumerate(data[bi:bi + per_row]):
            pad = pad_from is not None and bi + j >= pad_from
            cells += (f'<div class="by{" pad" if pad else ""}"><div class="c">{"·" if pad else char(byte)}</div>'
                      f'<div class="h">{byte:02X}</div></div>')
        row = bi // per_row
        html += f'<div class="blk{" on" if row == selected else ""}"><span class="lb">{label} {row + 1}</span>{cells}</div>'
    return html + "</div>"


def columns(cols, labels, cur=None, reveal=None, skip=(), per_line=24):
    """Letter columns: each column is a tuple of values (one per row).
    Row 0 is always shown; the other rows only for columns up to `reveal` (used by the animation).
    Long messages are split into lines of `per_line` columns, each with its own row labels."""
    head = '<div class="cu lab">' + "".join(f"<span>{l}</span>" for l in labels) + "</div>"
    html = '<div class="colgroup">'
    for start in range(0, max(len(cols), 1), per_line):
        html += f'<div class="cols" style="grid-template-columns:76px repeat({per_line},minmax(0,1fr))">' + head
        for i in range(start, min(start + per_line, len(cols))):
            cls = "cu" + (" on" if i == cur else "") + (" skip" if i in skip else "")
            cells = "".join(f"<span>{vis(str(v)) if (r == 0 or reveal is None or i <= reveal) else ''}</span>"
                            for r, v in enumerate(cols[i]))
            html += f'<div class="{cls}">{cells}</div>'
        html += "</div>"
    return html + "</div>"


def alphabet_map(rows, labels, hi=None, kw_row=None, kw_len=0):
    """26-column table (A–Z) with one highlighted column."""
    html = '<div class="amap" style="grid-template-columns:80px repeat(26,1fr)">'
    for r, (row, label) in enumerate(zip(rows, labels)):
        html += f'<span class="l">{label}</span>'
        for i, ch in enumerate(row):
            cls = "on" if i == hi else ("kw" if r == kw_row and i < kw_len else "")
            html += f'<span class="{cls}">{ch}</span>'
    return html + "</div>"


def pipe_html(stages, active):
    return '<div class="pipe">' + "".join(
        f'<div class="pp {"on" if i == active else "done" if i < active else ""}">{name}</div>'
        for i, name in enumerate(stages)) + "</div>"


def receiver(m):
    return "Eng. Hind" if m["sender"] == "student" else "The student"


# ======================================================================
# DES
# ======================================================================
def feistel_steps(R, k):
    """The f function step by step (same maths as des.feistel, keeping every value for display)."""
    e = des.permute(R, des.E, 32)
    x = e ^ k
    sboxes, s_out = [], 0
    for i in range(8):
        chunk = (x >> (42 - 6 * i)) & 0x3F
        row = ((chunk >> 4) & 0b10) | (chunk & 1)
        col = (chunk >> 1) & 0xF
        v = des.SBOX[i][row][col]
        sboxes.append((chunk, row, col, v))
        s_out = (s_out << 4) | v
    return e, x, sboxes, s_out, des.permute(s_out, des.P, 32)


def des_ctx(m, b):
    k = int(m["key"]["k"], 16)
    raw = m["text"].encode("utf-8")
    data = des.pad(raw)
    ct = bytes.fromhex(m["ct"])
    ct_blocks = [ct[i:i + 8] for i in range(0, len(ct), 8)]
    iv = int(m["iv"], 16)
    plain = int.from_bytes(data[b * 8:b * 8 + 8], "big")
    prev = iv if b == 0 else int.from_bytes(ct_blocks[b - 1], "big")
    x = plain ^ prev
    ip = des.permute(x, des.IP, 64)
    out, rounds = des.des_block(x, k, trace=True)
    states = [(ip >> 32, ip & 0xFFFFFFFF)] + [(int(r["L"], 16), int(r["R"], 16)) for r in rounds]
    L16, R16 = states[16]
    return dict(m=m, raw_len=len(raw), data=data, ct_blocks=ct_blocks, b=b, plain=plain, prev=prev,
                prev_label="IV" if b == 0 else f"C{b}", x=x, ip=ip, subkeys=des.generate_subkeys(k),
                states=states, swapped=(R16 << 32) | L16, out=out,
                back=des.des_block(out, k, decrypt=True) ^ prev, n_steps=16)


def des_text(c):
    html = lead('DES only works on <b>64-bit blocks</b> (8 bytes). The text is turned into bytes and padded '
                '(PKCS#7) to a multiple of 8. Dashed cells are padding.')
    html += byte_rows(c["data"], 8, selected=c["b"], pad_from=c["raw_len"])
    html += lead(f'Block {c["b"] + 1} as 64 bits:')
    return html + bit_rows(c["plain"], 64, ["bits 1–32", "bits 33–64"]) + legend()


def des_cbc(c):
    first = c["b"] == 0
    html = lead('<b>CBC mode:</b> before DES, the block is XORed with '
                + ("a random <b>IV</b> (this is the first block)." if first else f"the previous ciphertext block <b>C{c['b']}</b>.")
                + " That is why the same message never gives the same ciphertext twice.")
    html += eq_table([
        (f"Plaintext block {c['b'] + 1}", f"P{c['b'] + 1}", hx(c["plain"], 64), ""),
        ("Random IV" if first else "Previous ciphertext block", f"⊕ {c['prev_label']}", hx(c["prev"], 64), ""),
        ("Input to DES", "=", hx(c["x"], 64), "res"),
    ])
    html += bit_rows(c["plain"], 64, [f"P{c['b'] + 1}", ""]) + bit_rows(c["prev"], 64, [f"⊕ {c['prev_label']}", ""])
    return html + bit_rows(c["x"], 64, ["= DES input", ""], prev=c["plain"]) + legend(changed=True)


def des_ip(c):
    L0, R0 = c["states"][0]
    html = lead('<b>Initial Permutation:</b> the 64 bits are reordered by the fixed IP table (bit 58 moves to '
                'position 1, bit 50 to position 2, …). Then the block is split into <b>L₀</b> and <b>R₀</b>.')
    html += bit_rows(c["x"], 64, ["before IP", ""])
    html += bit_rows(c["ip"], 64, ["after IP → L₀", "R₀"], prev=c["x"]) + legend(changed=True)
    return html + eq_table([("Left half", "L₀", hx(L0, 32), ""), ("Right half", "R₀", hx(R0, 32), "")])


def des_round(c, r):
    (Lp, Rp), (L, R) = c["states"][r - 1], c["states"][r]
    K = c["subkeys"][r - 1]
    e, x, sboxes, s_out, f = feistel_steps(Rp, K)
    html = progress(16, r)
    html += lead(f'<b>Round {r} of 16.</b> The right half goes through f with round key K{r}; the result is '
                 'XORed into the left half, then the halves swap.')
    html += eq_table([
        ("Input", f"L{r - 1} | R{r - 1}", f"{hx(Lp, 32)} | {hx(Rp, 32)}", ""),
        ("Expansion E (32 → 48 bits)", f"E(R{r - 1})", hx(e, 48), ""),
        (f"XOR with round key {r}", f"⊕ K{r}", hx(K, 48), ""),
        ("", "=", hx(x, 48), ""),
        ("8 S-boxes (48 → 32 bits)", "S(…)", hx(s_out, 32), ""),
        ("Permutation P", "f", hx(f, 32), ""),
        ("New right half", f"R{r} = L{r - 1} ⊕ f", hx(R, 32), "res"),
        ("New left half", f"L{r} = R{r - 1}", hx(L, 32), "res"),
    ])
    html += lead('S-boxes: 6 bits in → outer 2 bits pick the row, middle 4 pick the column → 4 bits out')
    html += '<div class="sbx">' + "".join(f'<div>S{i + 1}<br>{ch:06b}<br>r{row} c{col}<br><b>{v:X}</b></div>'
                                          for i, (ch, row, col, v) in enumerate(sboxes)) + "</div>"
    return html + bit_rows((L << 32) | R, 64, [f"L{r}", f"R{r}"], prev=(Lp << 32) | Rp) + legend(changed=True)


def des_cipher(c):
    ok = c["out"].to_bytes(8, "big") == c["ct_blocks"][c["b"]]
    html = lead('After round 16 the halves are swapped to <b>R₁₆ | L₁₆</b>, then the <b>Final Permutation</b> '
                '(IP⁻¹) gives the ciphertext block. This is what travels over the network.')
    html += bit_rows(c["swapped"], 64, ["R₁₆ | L₁₆", ""])
    html += bit_rows(c["out"], 64, ["after FP", ""], prev=c["swapped"]) + legend(changed=True)
    html += eq_table([(f"Ciphertext block {c['b'] + 1}", f"C{c['b'] + 1}", hx(c["out"], 64), "res")])
    html += check(ok, "Same as the block that was actually sent")
    parts = "".join(f'<span class="{"on" if i == c["b"] else ""}">{blk.hex().upper()}</span> '
                    for i, blk in enumerate(c["ct_blocks"]))
    return html + lead(f'Full ciphertext ({len(c["ct_blocks"])} blocks):') + f'<div class="cipher">{parts}</div>'


def des_decrypt(c):
    back_bytes = c["back"].to_bytes(8, "big")
    text = "".join(char(ch) if c["b"] * 8 + j < c["raw_len"] else "·" for j, ch in enumerate(back_bytes))
    html = lead(f'<b>{receiver(c["m"])}</b> runs the <b>same 16 rounds</b> with the round keys in reverse order '
                '(K16 → K1), then XORs with the same IV / previous block.')
    html += eq_table([
        ("Received ciphertext block", f"C{c['b'] + 1}", hx(c["out"], 64), ""),
        ("DES decryption (K16 … K1)", "DES⁻¹", hx(c["back"] ^ c["prev"], 64), ""),
        ("Undo CBC", f"⊕ {c['prev_label']}", hx(c["prev"], 64), ""),
        ("Recovered plaintext block", f"P{c['b'] + 1}", hx(c["back"], 64), "res"),
        ("As text", "", f"“{text}”", "res"),
    ])
    return html + bit_rows(c["back"], 64, ["recovered", ""]) + legend() + check(c["back"] == c["plain"], "Identical to the original block")


def des_view(c, i, step):
    return [des_text, des_cbc, des_ip, lambda c: des_round(c, step), des_cipher, des_decrypt][i](c)


# ======================================================================
# RSA
# ======================================================================
def rsa_ctx(m, b):
    e, n, d = m["key"]["e"], m["key"]["n"], m["key"]["d"]
    data = m["text"].encode("utf-8")
    size = (n.bit_length() - 1) // 8
    chunk = data[b * size:(b + 1) * size]
    mval = int.from_bytes(chunk, "big")
    c = m["chunks"][b]
    steps, r = [], 1  # square-and-multiply, left to right over the bits of e
    for bit in bin(e)[2:]:
        sq = r * r % n
        r = sq * mval % n if bit == "1" else sq
        steps.append((bit, r))
    return dict(m=m, e=e, n=n, d=d, size=size, chunk=chunk, b=b, n_chunks=len(m["chunks"]), mval=mval,
                c=c, steps=steps, back=rsa.decrypt(c, (d, n)), n_steps=len(steps))


def rsa_text(c):
    html = lead('RSA works on <b>numbers</b>, not text. The bytes of the message are read as one big integer <b>m</b>. '
                f'm must be smaller than n, so messages longer than {c["size"]} bytes are split into chunks.')
    html += byte_rows(c["chunk"], 16, label="Bytes")
    html += eq_table([
        ("Bytes as one number (hex)", "m", big(c["mval"]), ""),
        ("Same number in decimal", "m", short(str(c["mval"]), 48), ""),
        ("Check: m is smaller than n", "m < n", "yes" if c["mval"] < c["n"] else "no", "res"),
    ])
    return html + (lead(f'This is chunk {c["b"] + 1} of {c["n_chunks"]}.') if c["n_chunks"] > 1 else "")


def rsa_keys(c):
    owner = "Eng. Hind" if c["m"]["sender"] == "student" else "the student"
    html = lead(f'The message goes to <b>{owner}</b>, so it is encrypted with <b>{owner}\'s public key</b>. '
                'Anyone can encrypt with (e, n); only the owner of d can decrypt.')
    return html + eq_table([
        ("Public exponent", "e", f"{c['e']}  =  {bin(c['e'])[2:]} in binary", ""),
        ("Modulus n = p · q", "n", big(c["n"]), ""),
        ("Private exponent (secret)", "d", big(c["d"]), ""),
        ("Encryption", "c =", "mᵉ mod n", "res"),
        ("Decryption", "m =", "cᵈ mod n", "res"),
    ])


def rsa_power(c, t):
    bits = bin(c["e"])[2:]
    html = progress(len(bits), t, labels=list(bits))
    html += lead('<b>Square-and-multiply.</b> m<sup>65537</sup> would have millions of digits, so we walk through the '
                 'bits of e (above): <b>square</b> at every bit, and also <b>multiply by m</b> when the bit is 1. '
                 'Every step is reduced mod n, so the numbers stay 1024 bits.')
    rows = [(f"Step {i}: bit = {bit}", "square, × m" if bit == "1" else "square", big(r),
             "on" if i == t else "fut" if i > t else "") for i, (bit, r) in enumerate(c["steps"], start=1)]
    return html + eq_table(rows)


def rsa_cipher(c):
    ok = c["steps"][-1][1] == c["c"] == pow(c["mval"], c["e"], c["n"])
    html = lead('<b>c</b> is what travels over the network. Getting m back without d means factoring n into p and q, '
                'which is not practical for a 1024-bit n.')
    html += eq_table([("Ciphertext", "c", big(c["c"]), "res")]) + check(ok, "Same as the value that was sent, and equal to pow(m, e, n)")
    return html + lead("Full ciphertext:") + f'<div class="cipher">{c["c"]:X}</div>'


def rsa_decrypt(c):
    raw = c["back"].to_bytes((c["back"].bit_length() + 7) // 8, "big")
    html = lead(f'<b>{receiver(c["m"])}</b> uses the private key: m = c<sup>d</sup> mod n. d has {c["d"].bit_length()} '
                f'bits, so the same square-and-multiply takes about {c["d"].bit_length()} squarings.')
    html += eq_table([
        ("Received ciphertext", "c", big(c["c"]), ""),
        ("Raise to d, mod n", "cᵈ mod n", big(c["back"]), ""),
        ("Number back to text", "", f"“{raw.decode('utf-8', errors='replace')}”", "res"),
    ])
    return html + check(c["back"] == c["mval"], "Identical to the original message")


def rsa_view(c, i, step):
    return [rsa_text, rsa_keys, lambda c: rsa_power(c, step), rsa_cipher, rsa_decrypt][i](c)


# ======================================================================
# Monoalphabetic
# ======================================================================
def letter_ctx(m):
    text = m["text"].upper()
    idx = [i for i, ch in enumerate(text) if ch in A]
    return text, idx


def mono_ctx(m, _):
    text, idx = letter_ctx(m)
    kw = m["key"]["keyword"]
    kw_len = len(cl.mono_alphabet(kw)) - len([ch for ch in A if ch not in cl.letters_only(kw)])
    return dict(m=m, text=text, idx=idx, ct=m["ct"], alpha=cl.mono_alphabet(kw), kw=kw, kw_len=kw_len,
                n_steps=max(1, len(idx)))


def mono_view(c, i, t):
    text, ct, alpha = c["text"], c["ct"], c["alpha"]
    skip = {j for j, ch in enumerate(text) if ch not in A}
    if i == 0:
        html = lead(f'The cipher alphabet is the keyword <b>{c["kw"].upper()}</b> (repeated letters removed, in blue) '
                    'followed by the rest of the alphabet. Every plain letter is always replaced by the letter under it.')
        return html + alphabet_map([A, alpha], ["plain", "cipher"], kw_row=1, kw_len=c["kw_len"])
    if i == 1:
        if not c["idx"]:
            return lead("This message has no letters to substitute.")
        p = c["idx"][t - 1]
        x = A.index(text[p])
        html = progress(len(c["idx"]), t, labels=[text[j] for j in c["idx"]]) if len(c["idx"]) <= 40 else ""
        html += lead("Look up each letter in the top row and write the letter under it. Spaces and punctuation stay as they are.")
        html += alphabet_map([A, alpha], ["plain", "cipher"], hi=x)
        html += formula(f"{text[p]}  →  <b>{alpha[x]}</b>")
        return html + columns(list(zip(text, ct)), ["plain", "cipher"], cur=p, reveal=p, skip=skip)
    html = lead(f'<b>{receiver(c["m"])}</b> does the reverse: finds each cipher letter in the <b>bottom</b> row and reads the letter above it.')
    html += alphabet_map([alpha, A], ["cipher", "plain"])
    html += columns(list(zip(ct, c["m"]["received"])), ["cipher", "plain"], skip=skip)
    return html + check(c["m"]["received"] == text, "Recovered the message")


# ======================================================================
# Affine
# ======================================================================
def affine_ctx(m, _):
    text, idx = letter_ctx(m)
    a, b = m["key"]["a"], m["key"]["b"]
    return dict(m=m, text=text, idx=idx, ct=m["ct"], a=a, b=b, a_inv=pow(a, -1, 26), n_steps=max(1, len(idx)))


def affine_view(c, i, t):
    text, ct, a, b, ai = c["text"], c["ct"], c["a"], c["b"], c["a_inv"]
    skip = {j for j, ch in enumerate(text) if ch not in A}
    if i == 0:
        html = lead('Every letter becomes a number (A = 0 … Z = 25), then <b>E(x) = (a·x + b) mod 26</b>. '
                    '<b>a</b> must share no factor with 26, otherwise two letters would map to the same one and '
                    'decryption would be impossible.')
        html += alphabet_map([A, [str(n) for n in range(26)]], ["letter", "number"])
        return html + eq_table([
            ("Multiplier", "a", a, ""), ("Shift", "b", b, ""),
            ("a and 26 share no factor", "gcd(a, 26)", "1", "res"),
            ("Inverse of a (needed to decrypt)", "a⁻¹", f"{ai}   because {a}·{ai} mod 26 = {a * ai % 26}", "res"),
        ])
    cols = [(ch, A.index(ch), (a * A.index(ch) + b) % 26, ct[j]) if ch in A else (ch, "", "", ch)
            for j, ch in enumerate(text)]
    if i == 1:
        if not c["idx"]:
            return lead("This message has no letters to encrypt.")
        p = c["idx"][t - 1]
        x = A.index(text[p])
        html = lead("Each letter, one by one: x = letter number, y = (a·x + b) mod 26, then y back to a letter.")
        html += formula(f"{text[p]} = {x}  →  ({a}·{x} + {b}) mod 26 = {a * x + b} mod 26 = <b>{(a * x + b) % 26}</b>  →  <b>{ct[p]}</b>")
        return html + columns(cols, ["plain", "x", "y", "cipher"], cur=p, reveal=p, skip=skip)
    html = lead(f'<b>{receiver(c["m"])}</b> uses the inverse: <b>D(y) = a⁻¹·(y − b) mod 26</b>, with a⁻¹ = {ai}. (y = cipher letter number, x = recovered letter number)')
    if c["idx"]:
        y = A.index(ct[c["idx"][0]])
        html += formula(f"{ct[c['idx'][0]]} = {y}  →  {ai}·({y} − {b}) mod 26 = <b>{ai * (y - b) % 26}</b>  →  <b>{A[ai * (y - b) % 26]}</b>")
    dcols = [(ch, A.index(ch), ai * (A.index(ch) - b) % 26, c["m"]["received"][j]) if ch in A else (ch, "", "", ch)
             for j, ch in enumerate(ct)]
    html += columns(dcols, ["cipher", "y", "x", "plain"], skip=skip)
    return html + check(c["m"]["received"] == text, "Recovered the message")


# ======================================================================
# Vigenère
# ======================================================================
def vig_ctx(m, _):
    text, idx = letter_ctx(m)
    return dict(m=m, text=text, idx=idx, ct=m["ct"], kw=m["key"]["keyword"],
                stream=cl.vigenere_stream(text, m["key"]["keyword"]), n_steps=max(1, len(idx)))


def vig_view(c, i, t):
    text, ct, stream = c["text"], c["ct"], c["stream"]
    skip = {j for j, ch in enumerate(text) if ch not in A}
    if i == 0:
        html = lead(f'The keyword <b>{cl.letters_only(c["kw"])}</b> is repeated under the message (letters only). '
                    'Each key letter tells how far to shift the letter above it: A = 0, B = 1, …, Z = 25.')
        return html + columns(list(zip(text, stream)), ["plain", "key"], skip=skip)
    if i == 1:
        if not c["idx"]:
            return lead("This message has no letters to encrypt.")
        p = c["idx"][t - 1]
        x, k = A.index(text[p]), A.index(stream[p])
        shifted = A[k:] + A[:k]
        html = lead(f'Shift each letter by its key letter. The bottom row is the alphabet shifted by <b>{stream[p]}</b> '
                    '(one row of the Vigenère table).')
        html += alphabet_map([A, shifted], ["plain", f"row {stream[p]}"], hi=x)
        html += formula(f"{text[p]} ({x}) + {stream[p]} ({k}) = {x + k} mod 26 = <b>{(x + k) % 26}</b>  →  <b>{ct[p]}</b>")
        return html + columns(list(zip(text, stream, ct)), ["plain", "key", "cipher"], cur=p, reveal=p, skip=skip)
    html = lead(f'<b>{receiver(c["m"])}</b> shifts back: <b>plain = (cipher − key) mod 26</b>.')
    if c["idx"]:
        p = c["idx"][0]
        y, k = A.index(ct[p]), A.index(stream[p])
        html += formula(f"{ct[p]} ({y}) − {stream[p]} ({k}) = {y - k} mod 26 = <b>{(y - k) % 26}</b>  →  <b>{A[(y - k) % 26]}</b>")
    html += columns(list(zip(ct, stream, c["m"]["received"])), ["cipher", "key", "plain"], skip=skip)
    return html + check(c["m"]["received"] == text, "Recovered the message")


# ======================================================================
# Vernam (one-time pad)
# ======================================================================
def vernam_ctx(m, _):
    data = m["text"].encode("utf-8")
    key = bytes.fromhex(m["key"]["pad"])
    ct = bytes.fromhex(m["ct"].replace(" ", ""))
    return dict(m=m, data=data, key=key, ct=ct, n_steps=max(1, len(data)))


def vernam_view(c, i, t):
    data, key, ct = c["data"], c["key"], c["ct"]
    if i == 0:
        html = lead('<b>One-time pad:</b> a truly random key, exactly as long as the message, used only once. '
                    'Each byte of the message will be XORed with the key byte at the same position.')
        return html + columns([(char(p), f"{p:02X}", f"{k:02X}") for p, k in zip(data, key)], ["char", "message", "key"])
    if i == 1:
        p, k, x = data[t - 1], key[t - 1], ct[t - 1]
        html = lead('XOR bit by bit: 1 when the two bits are different, 0 when they are the same.')
        html += bits8(p, f"“{char(p)}”  {p:02X}") + bits8(k, f"⊕ key  {k:02X}") + bits8(x, f"= cipher  {x:02X}", prev=p)
        html += legend(changed=True)
        html += formula(f"{p:02X} ⊕ {k:02X} = <b>{x:02X}</b>")
        cols = [(char(a), f"{a:02X}", f"{b:02X}", f"{d:02X}") for a, b, d in zip(data, key, ct)]
        return html + columns(cols, ["char", "message", "key", "cipher"], cur=t - 1, reveal=t - 1)
    html = lead(f'<b>{receiver(c["m"])}</b> has the same key and XORs again: (m ⊕ k) ⊕ k = m. '
                'Without the key, every message of the same length is equally possible.')
    cols = [(f"{d:02X}", f"{b:02X}", f"{d ^ b:02X}", char(d ^ b)) for d, b in zip(ct, key)]
    html += columns(cols, ["cipher", "key", "message", "char"])
    return html + check(c["m"]["received"] == c["m"]["text"], "Recovered the message")


# ======================================================================
# Rail Fence
# ======================================================================
def rail_ctx(m, _):
    text, depth = m["text"], m["key"]["depth"]
    return dict(m=m, text=text, depth=depth, pat=cl.rail_pattern(len(text), depth), ct=m["ct"], n_steps=max(1, len(text)))


def rail_grid(text, pat, depth, upto=None, cur=None, fade_rows=None):
    n = len(text)
    html = f'<div class="gridwrap"><div class="grid" style="grid-template-columns:62px repeat({n},minmax(20px,34px))">'
    for r in range(depth):
        html += f'<span class="l">rail {r + 1}</span>'
        for i in range(n):
            if pat[i] == r and (upto is None or i <= upto):
                cls = "on" if i == cur else ("dim" if fade_rows is not None and r not in fade_rows else "")
                html += f'<span class="{cls}">{vis(text[i])}</span>'
            else:
                html += '<span class="e">·</span>'
    return html + "</div></div>"


def rail_view(c, i, t):
    text, pat, depth, ct = c["text"], c["pat"], c["depth"], c["ct"]
    if i == 0:
        html = lead(f'Write the message in a <b>zigzag</b> over <b>{depth} rails</b>: down to the last rail, then back up, and so on. '
                    'Spaces are characters too (shown as ␣).')
        return html + rail_grid(text, pat, depth, upto=t - 1, cur=t - 1)
    rails = ["".join(text[j] for j in range(len(text)) if pat[j] == r) for r in range(depth)]
    if i == 1:
        html = lead('Now read the rails <b>one after another</b>, left to right. That is the ciphertext.')
        html += rail_grid(text, pat, depth)
        html += eq_table([(f"Rail {r + 1}", "", vis_all(rails[r]), "") for r in range(depth)] +
                         [("Ciphertext = rails joined", "", vis_all(ct), "res")])
        return html
    counts = [len(r) for r in rails]
    html = lead(f'<b>{receiver(c["m"])}</b> knows the length ({len(ct)}) and the number of rails, so they know how many '
                f'characters each rail holds: <b>{", ".join(map(str, counts))}</b>. They cut the ciphertext into those '
                'pieces, put them back on the rails, and read in zigzag.')
    html += rail_grid(text, pat, depth)
    html += eq_table([("Read in zigzag", "", vis_all(c["m"]["received"]), "res")])
    return html + check(c["m"]["received"] == text, "Recovered the message")


def vis_all(s):
    return "".join(vis(ch) for ch in s)


# ======================================================================
# Row Transposition
# ======================================================================
def row_ctx(m, _):
    key = m["key"]["key"]
    return dict(m=m, text=m["text"], key=key, rows=cl.row_grid(m["text"], key), order=cl.row_order(key),
                ct=m["ct"], n_steps=len(key))


def row_grid_html(c, read=(), cur=None):
    key, rows, n_text = c["key"], c["rows"], len(c["text"])
    cols = len(key)
    html = f'<div class="gridwrap"><div class="grid" style="grid-template-columns:repeat({cols},40px);width:max-content">'
    html += "".join(f'<span class="h">{d}</span>' for d in key)
    for r, row in enumerate(rows):
        for ci, ch in enumerate(row):
            filler = r * cols + ci >= n_text
            cls = "on" if ci == cur else "past" if ci in read else ""
            html += f'<span class="{cls}{" dim" if filler else ""}">{vis(ch)}</span>'
    return html + "</div></div>"


def row_view(c, i, t):
    key, rows, order = c["key"], c["rows"], c["order"]
    if i == 0:
        html = lead(f'Write the message <b>row by row</b> under the key <b>{key}</b> ({len(key)} columns). '
                    'The last row is filled with X (dashed).')
        return html + row_grid_html(c)
    if i == 1:
        col = order[t - 1]
        so_far = "".join("".join(r[cc] for r in rows) for cc in order[:t])
        html = lead(f'Read the columns <b>top to bottom</b> in the order of the key digits: column “1” first, then “2”, … '
                    f'Now reading column “{t}”.')
        html += row_grid_html(c, read=set(order[:t - 1]), cur=col)
        html += eq_table([(f"Column “{t}”", "", vis_all("".join(r[col] for r in rows)), ""),
                          ("Ciphertext so far", "", vis_all(so_far), "res")])
        return html
    n_rows = len(rows)
    html = lead(f'<b>{receiver(c["m"])}</b> cuts the ciphertext into {len(key)} pieces of {n_rows}, writes each piece down '
                'its column (in key order), then reads the rows. The X fillers at the end are not part of the message.')
    html += row_grid_html(c)
    html += eq_table([("Read row by row", "", vis_all(c["m"]["received"]), "res")])
    return html + check(c["m"]["received"].rstrip("X") == c["text"].rstrip("X"), "Recovered the message")


# ======================================================================
# Playfair
# ======================================================================
def pf_ctx(m, _):
    kw = m["key"]["keyword"]
    sq = cl.playfair_square(kw)
    prep = cl.playfair_prepare(m["text"])
    res = [(p, *cl.playfair_pair(sq, p)) for p, _ in prep]
    kw_len = len(sq) - len([ch for ch in A.replace("J", "") if ch not in cl.letters_only(kw).replace("J", "I")])
    return dict(m=m, kw=kw, sq=sq, prep=prep, res=res, kw_len=kw_len, n_steps=max(1, len(res)))


def pf_square(sq, kw_len=0, src="", dst=""):
    html = '<div class="grid sq" style="width:max-content">'
    for i, ch in enumerate(sq):
        cls = "src" if ch in src else "dst" if ch in dst else ("kw" if i < kw_len else "")
        html += f'<span class="{cls}">{"I/J" if ch == "I" else ch}</span>'
    return html + "</div>"


PF_RULES = {
    "row": "Same <b>row</b> → each letter is replaced by the letter to its <b>right</b> (wrapping around).",
    "column": "Same <b>column</b> → each letter is replaced by the letter <b>below</b> it (wrapping around).",
    "rectangle": "Different row and column → they form a <b>rectangle</b>: each letter is replaced by the letter in "
                 "its own row but in the <b>other letter's column</b>.",
}


def pf_view(c, i, t):
    sq, res = c["sq"], c["res"]
    if not res:
        return lead("This message has no letters to encrypt.")
    if i == 0:
        html = lead(f'Build a <b>5×5 square</b>: the keyword <b>{cl.letters_only(c["kw"])}</b> first (in blue, no repeats), '
                    'then the rest of the alphabet. I and J share one cell.')
        return html + pf_square(sq, kw_len=c["kw_len"])
    if i == 1:
        html = lead('Prepare the text: letters only, J → I, split into <b>pairs</b>. If a pair has the same letter twice, '
                    'or a letter is left alone at the end, an <b>X</b> is added (pairs with an X filler are highlighted).')
        cols = [(p[0], p[1]) for p, _ in c["prep"]]
        fill = [j for j, (_, f) in enumerate(c["prep"]) if f]
        html += '<div class="cols" style="flex-wrap:wrap">' + "".join(
            f'<div class="cu{" on" if j in fill else ""}"><span>{a}{b}</span></div>' for j, (a, b) in enumerate(cols)) + "</div>"
        return html
    if i == 2:
        pair, out, rule = res[t - 1]
        html = progress(len(res), t, labels=[p for p, _, _ in res]) if len(res) <= 24 else ""
        html += lead(PF_RULES[rule])
        html += f'<div style="display:flex;gap:28px;align-items:center;flex-wrap:wrap">{pf_square(sq, src=pair, dst=out)}'
        html += formula(f"{pair}  →  <b>{out}</b><br><small>pink = pair · green = result</small>") + "</div>"
        return html + columns([(p, o) for p, o, _ in res], ["pair", "cipher"], cur=t - 1, reveal=t - 1, per_line=12)
    html = lead(f'<b>{receiver(c["m"])}</b> uses the same square with the rules reversed: same row → letter to the '
                '<b>left</b>, same column → letter <b>above</b>, rectangle → same as before. Then they drop the X fillers while reading.')
    dec = c["m"]["received"]
    html += columns([(o, dec[2 * j:2 * j + 2]) for j, (_, o, _) in enumerate(res)], ["cipher", "plain"], per_line=12)
    return html + check(dec == "".join(p for p, _ in c["prep"]), "Recovered the prepared text")


# ======================================================================
# Hill (2x2)
# ======================================================================
def hill_ctx(m, _):
    K = m["key"]["K"]
    pairs = cl.hill_pairs(m["text"])
    return dict(m=m, K=K, pairs=pairs, out=[cl.hill_apply(K, p) for p in pairs], det=cl.hill_det(K),
                inv=cl.hill_inverse(K), n_steps=max(1, len(pairs)))


def mat(M):
    return '<table class="mat">' + "".join("<tr>" + "".join(f"<td>{v}</td>" for v in row) + "</tr>" for row in M) + "</table>"


def hill_view(c, i, t):
    K, pairs, out = c["K"], c["pairs"], c["out"]
    if not pairs:
        return lead("This message has no letters to encrypt.")
    if i == 0:
        html = lead('The key is a <b>2×2 matrix K</b>. To be able to decrypt, K must have an inverse mod 26, which means '
                    'its determinant must share no factor with 26.')
        html += f'<div class="matrow">K = {mat(K)}</div>'
        return html + eq_table([
            ("Determinant", "ad − bc", f"{K[0][0]}·{K[1][1]} − {K[0][1]}·{K[1][0]} = {K[0][0] * K[1][1] - K[0][1] * K[1][0]} ≡ {c['det']} (mod 26)", ""),
            ("Shares no factor with 26", "gcd(det, 26)", "1  →  K is invertible", "res"),
        ])
    if i == 1:
        html = lead('Letters only, turned into numbers (A = 0 … Z = 25), grouped in <b>pairs</b> (column vectors). '
                    + ("An X was added to make the length even." if len(cl.letters_only(c["m"]["text"])) % 2 else ""))
        return html + columns([(p, f"{A.index(p[0])},{A.index(p[1])}") for p in pairs], ["pair", "numbers"], per_line=12)
    if i == 2:
        p, o = pairs[t - 1], out[t - 1]
        x, y = A.index(p[0]), A.index(p[1])
        r1, r2 = K[0][0] * x + K[0][1] * y, K[1][0] * x + K[1][1] * y
        html = progress(len(pairs), t, labels=pairs) if len(pairs) <= 24 else ""
        html += lead('Multiply the key matrix by the pair vector, then take each result mod 26.')
        html += (f'<div class="matrow">{mat(K)} × {mat([[f"{x} ({p[0]})"], [f"{y} ({p[1]})"]])} = {mat([[r1], [r2]])} '
                 f'mod 26 = {mat([[f"{r1 % 26} ({o[0]})"], [f"{r2 % 26} ({o[1]})"]])}</div>')
        html += formula(f"c₁ = ({K[0][0]}·{x} + {K[0][1]}·{y}) mod 26 = <b>{r1 % 26}</b> → <b>{o[0]}</b><br>"
                        f"c₂ = ({K[1][0]}·{x} + {K[1][1]}·{y}) mod 26 = <b>{r2 % 26}</b> → <b>{o[1]}</b>")
        return html + columns(list(zip(pairs, out)), ["pair", "cipher"], cur=t - 1, reveal=t - 1, per_line=12)
    inv, det = c["inv"], c["det"]
    di = pow(det, -1, 26)
    html = lead(f'<b>{receiver(c["m"])}</b> multiplies by the <b>inverse matrix</b>: K⁻¹ = det⁻¹ · adj(K) mod 26.')
    html += (f'<div class="matrow">det⁻¹ = {di} &nbsp;(because {det}·{di} mod 26 = 1) &nbsp;&nbsp; '
             f'adj(K) = {mat([[K[1][1], -K[0][1]], [-K[1][0], K[0][0]]])} &nbsp; K⁻¹ = {mat(inv)}</div>')
    dec = c["m"]["received"]
    html += columns([(o, dec[2 * j:2 * j + 2]) for j, o in enumerate(out)], ["cipher", "plain"], per_line=12)
    return html + check(dec == "".join(pairs), "Recovered the text (with the X padding, if any)")


# ======================================================================
# Registry
# ======================================================================
def simple(m):
    return 1


ALGOS = {
    "DES": dict(group="Modern", note="Symmetric block cipher: 64-bit blocks, 16 Feistel rounds, CBC mode. The key was shared with RSA at the start.",
                stages=["1 · Text", "2 · CBC", "3 · IP", "4 · Rounds", "5 · Cipher", "6 · Decrypt"],
                loop=3, final=4, step="Round", ctx=des_ctx, view=des_view,
                parts=lambda m: len(m["ct"]) // 16, part="Block"),
    "RSA": dict(group="Modern", note="Asymmetric: encrypted with the receiver's public key (e, n), decrypted with their private key d.",
                stages=["1 · Text → number", "2 · Keys", "3 · mᵉ mod n", "4 · Cipher", "5 · Decrypt"],
                loop=2, final=3, step="Step", ctx=rsa_ctx, view=rsa_view,
                parts=lambda m: len(m["chunks"]), part="Chunk"),
    "Monoalphabetic": dict(group="Substitution", note="Every letter is always replaced by the same letter of a keyword-based cipher alphabet.",
                           stages=["1 · Key alphabet", "2 · Substitute", "3 · Decrypt"],
                           loop=1, final=1, step="Letter", ctx=mono_ctx, view=mono_view, parts=simple, part=""),
    "Affine": dict(group="Substitution", note="Each letter x becomes (a·x + b) mod 26.",
                   stages=["1 · Key", "2 · Encrypt", "3 · Decrypt"],
                   loop=1, final=1, step="Letter", ctx=affine_ctx, view=affine_view, parts=simple, part=""),
    "Playfair": dict(group="Substitution", note="Substitution on letter pairs using a 5×5 key square.",
                     stages=["1 · Key square", "2 · Pairs", "3 · Encrypt pairs", "4 · Decrypt"],
                     loop=2, final=2, step="Pair", ctx=pf_ctx, view=pf_view, parts=simple, part=""),
    "Hill": dict(group="Substitution", note="Substitution on letter pairs using matrix multiplication mod 26.",
                 stages=["1 · Key matrix", "2 · Letters → numbers", "3 · Multiply", "4 · Decrypt"],
                 loop=2, final=2, step="Pair", ctx=hill_ctx, view=hill_view, parts=simple, part=""),
    "Vigenère": dict(group="Substitution", note="Polyalphabetic: each letter is shifted by the matching letter of a repeated keyword.",
                     stages=["1 · Key stream", "2 · Encrypt", "3 · Decrypt"],
                     loop=1, final=1, step="Letter", ctx=vig_ctx, view=vig_view, parts=simple, part=""),
    "Vernam": dict(group="Substitution", note="One-time pad: XOR with a random key as long as the message (a new key for every message).",
                   stages=["1 · Random key", "2 · XOR", "3 · Decrypt"],
                   loop=1, final=1, step="Byte", ctx=vernam_ctx, view=vernam_view, parts=simple, part=""),
    "Rail Fence": dict(group="Transposition", note="Transposition: write the text in a zigzag over several rails, then read rail by rail.",
                       stages=["1 · Zigzag", "2 · Read rails", "3 · Decrypt"],
                       loop=0, final=1, step="Character", ctx=rail_ctx, view=rail_view, parts=simple, part=""),
    "Row Transposition": dict(group="Transposition", note="Transposition: write the text in rows under a numeric key, read the columns in key order.",
                              stages=["1 · Write rows", "2 · Read columns", "3 · Decrypt"],
                              loop=1, final=1, step="Column", ctx=row_ctx, view=row_view, parts=simple, part=""),
}

