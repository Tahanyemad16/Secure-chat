import React, { useState, useEffect, useRef, useCallback, useMemo } from 'react';
import { createRoot } from 'react-dom/client';
import DOMPurify from 'dompurify';
import './style.css';
import './trace.css';

async function api(path, options = {}) {
  const response = await fetch(`/api${path}`, { credentials:'same-origin', ...options,
    headers:{'Content-Type':'application/json', ...options.headers} });
  const data = await response.json();
  if (!response.ok) {
    const error=new Error(typeof data.detail==='string'?data.detail:'Please check your inputs and try again.');
    error.status=response.status; throw error;
  }
  return data;
}
const paths={expand:'M8 3H3v5m0-5 6 6m7-6h5v5m0-5-6 6M3 16v5h5m-5 0 6-6m12 1v5h-5m5 0-6-6',collapse:'M3 8h5V3m0 5L2 2m14 1v5h5m-5 0 6-6M8 21v-5H3m5 0-6 6m19-6h-5v5m0-5 6 6',sun:'M16 12a4 4 0 1 1-8 0 4 4 0 0 1 8 0ZM12 2v2m0 16v2M2 12h2m16 0h2M4.93 4.93l1.42 1.42m11.3 11.3 1.42 1.42M4.93 19.07l1.42-1.42m11.3-11.3 1.42-1.42',moon:'M20.9 13.1A9 9 0 0 1 10.9 3.1 9 9 0 1 0 20.9 13.1Z',send:'M12 19V5m-6 6 6-6 6 6',close:'m6 6 12 12M6 18 18 6',play:'m8 5 11 7-11 7Z',pause:'M8 5v14M16 5v14',next:'m9 5 7 7-7 7',previous:'m15 5-7 7 7 7',replay:'M3 10a9 9 0 1 1 1 8M3 4v6h6',settings:'M4 7h16M4 17h16M8 4v6M16 14v6',lock:'M6 10h12v11H6ZM8 10V6a4 4 0 0 1 8 0v4',copy:'M8 8h12v13H8ZM16 8V3H3v13h5',check:'m5 12 4 4L19 6',info:'M12 11v6M12 7h.01'};
function Icon({name,...props}) {return <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" {...props}><path d={paths[name]||paths.info}/></svg>}
function useMedia(query){const [matches,set]=useState(()=>matchMedia(query).matches);useEffect(()=>{const media=matchMedia(query);const update=()=>set(media.matches);media.addEventListener('change',update);return()=>media.removeEventListener('change',update)},[query]);return matches}
function Copy({value,label='Copy ciphertext'}) {
  const [status,set]=useState('');
  useEffect(()=>{if(status){const t=setTimeout(()=>set(''),2500);return()=>clearTimeout(t)}},[status]);
  return <><button aria-live="polite" className="quiet copy" onClick={async()=>{try{await navigator.clipboard.writeText(value);set('Copied')}catch{set('Select the text to copy')}}}><Icon name={status==='Copied'?'check':'copy'}/>{status||label}</button></>;
}
function CipherReply({message,onView,onDecrypt,observer}){
  const decrypt=message.operation==='decrypt'&&!observer;
  const hashing=message.algo==='Password Hashing';
  const output=observer?message.ct:hashing?message.result:decrypt?message.result:message.ct;
  return <article className="reply-card"><header><img src="/assets/hind_avatar.png" alt="Eng. Hind"/><div><strong>Eng. Hind</strong><span>{hashing?(message.operation==='verify'?'Password verification':'Password hash'):decrypt?'Decrypted':'Encrypted'} message · {message.algo}</span></div><span className="sent-status"><Icon name="check"/>{hashing?'Completed':decrypt?'Decrypted successfully':'Encrypted & sent'}</span></header><pre dir="auto" className="cipher-result">{output||'(empty result)'}</pre>{decrypt&&['Hill','Playfair','Row Transposition'].includes(message.algo)&&<p className="normalization-note">Padding letters are preserved; ciphertext alone cannot identify original spaces or filler letters.</p>}<footer><button className="outline" onClick={()=>onView(message)}><Icon name="play"/>{hashing?'Show hashing steps':decrypt?'Show decryption steps':'Show encryption steps'}</button><Copy value={output} label={message.algo==='Password Hashing'?'Copy result':decrypt?'Copy plaintext':'Copy ciphertext'}/>{!hashing&&!decrypt&&!observer&&onDecrypt&&<button className="quiet" onClick={()=>onDecrypt(message)}>Decrypt this result</button>}</footer></article>
}

const defaults={AES:{k:'',iv:''},'Password Hashing':{encoded:''},DES:{iv:'',k:''},RSA:{},Monoalphabetic:{keyword:'ZEBRAS'},'Vigenère':{keyword:'DECEPTIVE'},Playfair:{keyword:'MONARCHY'},Hill:{matrix:'3 3 2 5'},Affine:{a:5,b:8},Vernam:{pad:''},'Rail Fence':{depth:3},'Row Transposition':{key:'4312567'}};
function KeySettings({algorithm,value,onChange,onClose,operation}){
  const ref=useRef(null);
  useEffect(()=>{const previous=document.activeElement;ref.current.showModal();return()=>previous?.focus()},[]);
  const field=(key,next)=>onChange({...value,[key]:next});
  return <dialog ref={ref} className="settings-dialog" onClose={onClose} onClick={e=>{if(e.target===ref.current)ref.current.close()}}><header><div><span className="eyebrow">Message {operation==='decrypt'?'decryption':'encryption'}</span><h2>{algorithm} settings</h2></div><button className="icon-button" aria-label="Close key settings" onClick={()=>ref.current.close()}><Icon name="close"/></button></header>
    {algorithm==='AES'&&<><p>AES-128 in CBC mode. Leave the key blank when encrypting to generate a random key. Decrypt this result reuses the saved key and IV.</p><label>AES key (32 hex characters)<input value={value.k} onChange={e=>field('k',e.target.value)}/></label>{operation==='decrypt'&&<label>Original IV (32 hex characters)<input value={value.iv} onChange={e=>field('iv',e.target.value)}/></label>}</>}
    {algorithm==='Password Hashing'&&<><p>PBKDF2-HMAC-SHA256 · 600,000 iterations · random salt. Hashing is one-way. To verify, paste a saved hash here and enter the candidate password in the composer.</p><label>Stored password hash<textarea value={value.encoded} onChange={e=>field('encoded',e.target.value)}/></label></>}
    {['DES','RSA','Vernam'].includes(algorithm)?<p>{algorithm==='DES'?'Uses the shared DES key established by the RSA key exchange.':algorithm==='RSA'?'Uses Eng. Hind’s public key for encryption and her private key for decryption.':operation==='decrypt'?'Use the original pad. Generating a new random pad cannot recover the message.':'A fresh random pad is generated once per message, exactly as long as its UTF-8 bytes.'}</p>:null}
    {operation==='decrypt'&&algorithm==='DES'&&<><label>Original IV (16 hex characters)<input autoFocus value={value.iv||''} onChange={e=>field('iv',e.target.value)}/></label><label>DES key (optional)<input value={value.k||''} onChange={e=>field('k',e.target.value)} placeholder="Leave blank to use this session’s shared key"/></label></>}
    {operation==='decrypt'&&algorithm==='Vernam'&&<label>Original one-time pad (hex)<textarea aria-label="Original one-time pad (hex)" aria-describedby="pad-help" rows="4" value={value.pad||''} onChange={e=>field('pad',e.target.value)}/><small id="pad-help">The exact pad used for encryption, one byte per ciphertext byte. Decrypt this result uses the saved pad automatically.</small></label>}
    {'keyword' in value&&<label>Keyword<input autoFocus value={value.keyword} maxLength={256} onChange={e=>field('keyword',e.target.value)}/></label>}
    {algorithm==='Affine'&&<div className="field-row"><label>Multiplier a<select value={value.a} onChange={e=>field('a',Number(e.target.value))}>{[1,3,5,7,9,11,15,17,19,21,23,25].map(a=><option key={a}>{a}</option>)}</select></label><label>Shift b<input type="number" min="0" max="25" value={value.b} onChange={e=>field('b',e.target.value===''?'':Number(e.target.value))}/></label></div>}
    {algorithm==='Hill'&&<label>2 × 2 key matrix<input autoFocus value={value.matrix} onChange={e=>field('matrix',e.target.value)}/><small>Enter four whole numbers: a b c d. Example: 3 3 2 5.</small></label>}
    {algorithm==='Rail Fence'&&<label>Number of rails<select value={value.depth} onChange={e=>field('depth',Number(e.target.value))}>{[2,3,4,5,6].map(n=><option key={n}>{n}</option>)}</select></label>}
    {algorithm==='Row Transposition'&&<label>Column key<input autoFocus value={value.key} maxLength={9} onChange={e=>field('key',e.target.value)}/><small>Each digit from 1 to n exactly once, for example 4312567.</small></label>}
    <footer><button className="primary" onClick={()=>ref.current.close()}>Done</button></footer></dialog>
}
function Composer({algorithms,algorithm,setAlgorithm,settings,setSettings,onSend,busy,observer,error,operation,setOperation}) {
  const [text,setText]=useState('');const [showSettings,setShowSettings]=useState(false);const input=useRef(null);
  const send=async e=>{e.preventDefault();if(!text.trim()||busy||observer)return;const succeeded=await onSend(text);if(succeeded){setText('');requestAnimationFrame(()=>input.current?.focus())}};
  const decrypt=operation==='decrypt';
  const hashing=algorithm==='Password Hashing';
  const maxLength=decrypt?20000:2000;
  const info=algorithms.find(a=>a.name===algorithm);
  const groups=[...new Set(algorithms.map(a=>a.group))];
  if(observer)return <div className="observer-composer"><Icon name="lock"/>Observer mode is read-only. Turn it off to write a message.</div>;
  return <div className="composer-area"><div className="composer-toolbar"><div className="operation-switch" role="group" aria-label="Message operation"><button type="button" aria-pressed={hashing?operation==='hash':!decrypt} disabled={busy} onClick={()=>setOperation(hashing?'hash':'encrypt')}>{hashing?'Hash':'Encrypt'}</button><button type="button" aria-pressed={hashing?operation==='verify':decrypt} disabled={busy} onClick={()=>setOperation(hashing?'verify':'decrypt')}>{hashing?'Verify':'Decrypt'}</button></div><label className="algorithm-select"><span>Algorithm</span><select aria-label={decrypt?'Message decryption algorithm':'Message encryption algorithm'} value={algorithm} onChange={e=>{setAlgorithm(e.target.value);setOperation(e.target.value==='Password Hashing'?'hash':algorithm==='Password Hashing'?'encrypt':operation)}} disabled={busy}>{groups.map(g=><optgroup label={g} key={g}>{algorithms.filter(a=>a.group===g).map(a=><option key={a.name} value={a.name}>{a.name}</option>)}</optgroup>)}</select></label><button className="quiet" onClick={()=>setShowSettings(true)} disabled={busy}><Icon name="settings"/>Key settings</button><details className="algorithm-info"><summary aria-label="About this algorithm"><Icon name="info"/></summary><div>{info?.note}<p>Key exchange establishes the shared DES key once. Message encryption is your choice for each message.</p></div></details></div>
    {['Hill','Playfair'].includes(algorithm)&&<p className="normalization-note">{decrypt?'Ciphertext needs complete English letter pairs; padding letters will be preserved.':'English letters only · spaces and punctuation removed · padding may be added'}</p>}
    {error&&<div className="error" role="alert">{error}</div>}
    <form className="composer" onSubmit={send}><textarea ref={input} aria-label="Message to Eng. Hind" placeholder={hashing?'Enter a password to hash or verify…':decrypt?"Paste ciphertext to decrypt…":"Message Eng. Hind…"} value={text} maxLength={maxLength} rows="2" disabled={busy} onChange={e=>setText(e.target.value)} onKeyDown={e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.nativeEvent.isComposing){e.preventDefault();send(e)}}}/><button className="send-button" type="submit" aria-label={hashing?(operation==='verify'?'Verify password':'Hash password'):decrypt?"Decrypt & Send":"Encrypt & Send"} title={hashing?(operation==='verify'?'Verify password':'Hash password'):decrypt?"Decrypt & Send":"Encrypt & Send"} disabled={busy||!text.trim()}>{busy?<span className="spinner"/>:<Icon name="send"/>}</button></form><div className="composer-hint"><span>Enter to {hashing?operation:decrypt?'decrypt':'encrypt'} & send · Shift + Enter for a new line</span><span>{text.length}/{maxLength}</span></div>
    {showSettings&&<KeySettings operation={operation} algorithm={algorithm} value={settings[algorithm]} onChange={value=>setSettings(s=>({...s,[algorithm]:value}))} onClose={()=>setShowSettings(false)}/>}</div>
}
const cleanTrace=html=>{
  const safe=DOMPurify.sanitize(html,{ALLOWED_TAGS:['div','span','b','strong','code','small','sub','sup','br','table','tbody','tr','td','i'],ALLOWED_ATTR:['class','style','title','aria-label']});
  const template=document.createElement('template');template.innerHTML=safe;
  for(const bit of template.content.querySelectorAll('.bits .b')){
    const value=bit.classList.contains('on')?'1':'0';bit.textContent=value;bit.setAttribute('aria-label',`bit ${value}`);
  }
  return template.innerHTML;
};
function Journey({message,autoPlay,observer,onComplete,onClose,onSessionExpired,expanded,onToggleExpand}){
  const reduced=useMedia('(prefers-reduced-motion: reduce)');
  const decrypt=message.operation==='decrypt';
  const [part,setPart]=useState(0),[meta,setMeta]=useState(null),[cursor,setCursor]=useState(0),[playing,setPlaying]=useState(autoPlay&&!reduced),[speed,setSpeed]=useState('1');
  const jumpToLast=useRef(false);
  const [frame,setFrame]=useState(null),[error,setError]=useState(''),[loading,setLoading]=useState(false),[retry,setRetry]=useState(0);
  const frames=useMemo(()=>meta?meta.stages.flatMap((_,stage)=>Array.from({length:stage===meta.loop?meta.n_steps:1},(_,n)=>({stage,step:n+1}))):[],[meta]);
  const current=frames[cursor];const finished=Boolean(meta&&cursor===frames.length-1&&part===meta.parts-1);
  useEffect(()=>{const controller=new AbortController();setError('');if(observer)return;setMeta(null);setFrame(null);api(`/messages/${message.id}/journey?part=${part}`,{signal:controller.signal}).then(setMeta).catch(e=>{if(e.name!=='AbortError'){setError(e.message);if(e.status===401)onSessionExpired()}});return()=>controller.abort()},[message.id,part,observer,retry,onSessionExpired]);
  useEffect(()=>{if(!current||observer)return;const controller=new AbortController();setLoading(true);setError('');api(`/messages/${message.id}/frame?part=${part}&stage=${current.stage}&step=${current.step}`,{signal:controller.signal}).then(data=>{setFrame({...data,position:{...current,part}});setLoading(false)}).catch(e=>{if(e.name!=='AbortError'){setError(e.message);setPlaying(false);setLoading(false);if(e.status===401)onSessionExpired()}});return()=>controller.abort()},[message.id,part,current?.stage,current?.step,observer,retry,onSessionExpired]);
  useEffect(()=>{if(reduced)setPlaying(false)},[reduced]);
  useEffect(()=>{if(frame&&finished&&!observer&&!loading&&frame.position.stage===current?.stage&&frame.position.step===current?.step&&frame.position.part===part){setPlaying(false);onComplete(message.id)}},[frame,finished,message.id,observer,onComplete,loading,current?.stage,current?.step,part]);
  const next=useCallback(()=>{if(!meta)return;if(cursor<frames.length-1)setCursor(c=>c+1);else if(part<meta.parts-1){setCursor(0);setPart(p=>p+1)}},[meta,cursor,frames.length,part]);
  useEffect(()=>{if(!playing||!frame||loading||observer||error||finished)return;const timer=setTimeout(next,(current?.stage===meta?.loop?360:750)/Number(speed));return()=>clearTimeout(timer)},[playing,frame,loading,observer,error,finished,next,speed,current?.stage,meta?.loop]);
  const replay=()=>{setCursor(0);setPart(0);setPlaying(!reduced)};
  const sanitized=useMemo(()=>cleanTrace(frame?.html||''),[frame?.html]);
  useEffect(()=>{if(meta&&jumpToLast.current){jumpToLast.current=false;setCursor(frames.length-1)}},[meta,frames.length]);
  const previous=()=>{setPlaying(false);if(cursor>0)setCursor(c=>c-1);else if(part>0){jumpToLast.current=true;setPart(p=>p-1)}};
  return <section className="journey"><header className="journey-header"><div><span className="eyebrow">See the computation</span><h2>{message.algo==='Password Hashing'?'Password hashing':decrypt?'Decryption':'Encryption'} journey</h2></div><div className="journey-header-actions"><button className="icon-button" aria-label={expanded?'Restore visualization':'Expand visualization'} title={expanded?'Restore visualization':'Expand visualization'} aria-expanded={expanded} aria-controls="journey-panel" onClick={onToggleExpand}><Icon name={expanded?'collapse':'expand'}/></button><button className="icon-button" aria-label={decrypt?'Close decryption journey':'Close encryption journey'} onClick={onClose}><Icon name="close"/></button></div></header><div className="journey-summary"><span className="algorithm-badge">{message.algo}</span><span>{decrypt?'Ciphertext → Plaintext':'You → Eng. Hind'}</span>{!observer&&<p>{message.text}</p>}</div>
    {observer?<div className="observer-note"><Icon name="lock"/><h3>What the network can see</h3><p>Original messages, private keys and internal computations are hidden.</p><pre className="cipher-result">{message.ct}</pre>{message.iv&&<p>Public IV: <code>{message.iv}</code></p>}<Copy value={message.ct}/></div>:<>
    <div className="playback"><button className="icon-button" aria-label={playing?'Pause':'Play'} disabled={!meta||reduced||finished} onClick={()=>setPlaying(p=>!p)}><Icon name={playing?'pause':'play'}/></button><button className="icon-button" aria-label="Previous step" disabled={!meta||(cursor===0&&part===0)} onClick={previous}><Icon name="previous"/></button><button className="icon-button" aria-label="Next step" disabled={!meta||finished} onClick={()=>{setPlaying(false);next()}}><Icon name="next"/></button><button className="quiet" disabled={!meta} onClick={replay}><Icon name="replay"/>Replay</button><label className="speed">Speed<select aria-label="Playback speed" value={speed} onChange={e=>setSpeed(e.target.value)}>{['0.5','1','2','4'].map(s=><option key={s} value={s}>{s}×</option>)}</select></label></div>
    {reduced&&<p className="muted">Reduced motion is enabled. Use Next and Previous to explore.</p>}
    {meta&&<><div className="journey-progress"><span>{meta.parts>1?`${meta.part_label} ${part+1} of ${meta.parts} · `:''}Step {cursor+1} of {frames.length}</span><span>{Math.round((cursor+1)/frames.length*100)}%</span></div><progress value={cursor+1} max={frames.length}/><nav className="stage-list" aria-label="Encryption stages">{meta.stages.map((name,stage)=><button key={name} aria-current={stage===current?.stage?'step':undefined} onClick={()=>{setPlaying(false);setCursor(frames.findIndex(f=>f.stage===stage))}}><span>{stage<current?.stage?'✓':stage+1}</span>{name.replace(/^\d+\s*·\s*/,'')}</button>)}</nav>{meta.parts>1&&<label className="part-select">Inspect {meta.part_label.toLowerCase()}<select value={part} onChange={e=>{setPlaying(false);setCursor(0);setPart(Number(e.target.value))}}>{Array.from({length:meta.parts},(_,i)=><option key={i} value={i}>{meta.part_label} {i+1}</option>)}</select></label>}</>}
    {error&&<div className="error" role="alert">{error}<button onClick={()=>setRetry(n=>n+1)}>Retry loading steps</button></div>}
    <div className="frame-content" aria-busy={loading}>{!frame&&!error?<div className="frame-loading"><span className="spinner"/>Loading actual computation…</div>:frame&&<>
      <div className="operation"><span className="eyebrow">{meta?.stages[frame.position.stage]}</span><p>{frame.operation}</p></div>
      {loading&&<p className="frame-updating" role="status">Loading next calculation…</p>}
      <div className="visual-legend" aria-label="Visualization color guide"><span><i className="input-swatch" aria-hidden="true"/>Input / key</span><span><i className="active-swatch" aria-hidden="true"/>Current / changing</span><span><i className="result-swatch" aria-hidden="true"/>Result</span></div>
      <div className="trace" role="region" aria-label="Detailed encryption calculation" dangerouslySetInnerHTML={{__html:sanitized}}/>
      <details className="advanced"><summary>Input and output summary</summary><div className="io-card"><span>Input</span><pre>{frame.input||'(empty)'}</pre></div><div className="operation-arrow" aria-hidden="true">↓</div><div className="io-card output"><span>Output <small>Δ current value</small></span><pre>{frame.output||'(empty)'}</pre></div></details>
    </>}</div>
    <div className="journey-result"><span className="eyebrow">Saved {message.algo==='Password Hashing'?message.operation:decrypt?'decryption':'encryption'} result</span><pre dir="auto" className="cipher-result">{message.algo==='Password Hashing'?message.result:decrypt?message.result:message.ct}</pre><Copy value={message.algo==='Password Hashing'?message.result:decrypt?message.result:message.ct} label={message.algo==='Password Hashing'?'Copy result':decrypt?'Copy plaintext':'Copy ciphertext'}/></div>
    <button className="quiet finish" onClick={()=>{setPlaying(false);onComplete(message.id)}}><Icon name="check"/>Finish & show {message.algo==='Password Hashing'?'password':decrypt?'decrypted':'encrypted'} reply</button>
    </>}
  </section>
}

const connectionStages=[
  {title:'Both sides create RSA key pairs',description:'Two primes p and q form n = p × q. The public key (e, n) is shared; the private exponent d stays secret.'},
  {title:'Student picks a random DES key',description:'Generate 8 random bytes. Both sides will use this same key for messages encrypted with DES.'},
  {title:'Student encrypts the key for Hind',description:'c = keyᵉ mod n. Encrypt the DES key with Hind’s public key, so only her private key can recover it.'},
  {title:'Hind decrypts and verifies the key',description:'key = cᵈ mod n. Hind recovers the DES key and checks it matches, without sending it in plaintext.'}
];
function ConnectionSteps({session,busy,playing,onPause,onNext,onContinue}){
  const stage=session?.handshake?.stage||0,handshake=session?.handshake||{};
  const values=[stage>=1?`Hind: n = ${handshake.modulus}\nStudent: n = ${handshake.student_modulus}\nPublic exponent e = ${handshake.exponent}`:null,
    stage>=2?`DES key = ${handshake.shared_key}`:null,
    stage>=3?`Encrypted session key c = ${handshake.encrypted_key}`:null,
    stage>=4?`Recovered DES key = ${handshake.recovered_key}\n✓ Both keys match`:null];
  return <section className="connection-journey" aria-label="RSA key exchange steps"><div className="connection-title"><div><span className="eyebrow">Before the conversation</span><h2>Establishing a shared key</h2></div><span className="muted" role="status">{stage===4?'Key exchange complete':`${stage} of 4 steps complete`}</span></div><ol className="connection-cards">{connectionStages.map((step,i)=><li key={step.title} className={`${i<stage?'done':''} ${busy&&i===stage?'active':''}`} aria-current={busy&&i===stage?'step':undefined}><span className="connection-number">{i<stage?<Icon name="check"/>:i+1}</span><h3>{step.title}</h3><p>{step.description}</p>{values[i]&&<code>{values[i]}</code>}</li>)}</ol>{session&&<div className="connection-controls">{stage<4?<><button className="quiet" disabled={busy} onClick={onPause}><Icon name={playing?'pause':'play'}/>{playing?'Pause walkthrough':'Play walkthrough'}</button><button className="outline" disabled={busy} onClick={onNext}>{busy?'Computing…':'Next connection step'}<Icon name="next"/></button></>:<button className="primary" onClick={onContinue}><Icon name="check"/>Continue to chat</button>}</div>}</section>
}

export function App(){
  const [algorithms,setAlgorithms]=useState([]),[session,setSession]=useState(null),[booting,setBooting]=useState(true),[busy,setBusy]=useState(false),[error,setError]=useState('');
  const [algorithm,setAlgorithm]=useState('DES'),[settings,setSettings]=useState(defaults),[selected,setSelected]=useState(null),[autoPlay,setAutoPlay]=useState(false),[revealed,setRevealed]=useState(()=>new Set());
  const [theme,setTheme]=useState(()=>{try{return localStorage.getItem('hind-theme')||'System'}catch{return 'System'}}),[keyExchange,setKeyExchange]=useState(false);
  const [connectionReviewed,setConnectionReviewed]=useState(false),[connectionPlaying,setConnectionPlaying]=useState(false);
  const systemDark=useMedia('(prefers-color-scheme: dark)'),reduced=useMedia('(prefers-reduced-motion: reduce)'),mobile=useMedia('(max-width: 800px)');
  const history=useRef(null),bottom=useRef(null),pendingRequest=useRef(null),toggleBusy=useRef(false),newButton=useRef(null),journeyFocus=useRef(null);
  const observer=Boolean(session?.observer),messages=session?.messages||[];
  const [expanded,setExpanded]=useState(false);
  const [operation,setOperation]=useState('encrypt');
  const connected=Boolean(session?.connected&&connectionReviewed);
  const isDark=theme==='Dark'||(theme==='System'&&systemDark);
  const sessionExpired=useCallback(()=>{setSession(null);setSelected(null);setError('Your connection expired. Start a new secure connection to continue.')},[]);
  useEffect(()=>{document.documentElement.dataset.theme=theme==='Dark'||(theme==='System'&&systemDark)?'dark':'light';try{localStorage.setItem('hind-theme',theme)}catch{}},[theme,systemDark]);
  useEffect(()=>{let active=true;Promise.all([api('/algorithms'),api('/session').catch(e=>{if(e.status===401)return null;throw e})]).then(([list,state])=>{if(active){setAlgorithms(list);setSession(state);setConnectionReviewed(Boolean(state?.connected));setRevealed(new Set((state?.messages||[]).map(m=>m.id)))}}).catch(e=>active&&setError(e.message)).finally(()=>active&&setBooting(false));return()=>{active=false}},[]);
  useEffect(()=>{bottom.current?.scrollIntoView({block:'end',behavior:reduced?'instant':'smooth'})},[messages.length,revealed,reduced]);
  const complete=useCallback(id=>setRevealed(old=>old.has(id)?old:new Set([...old,id])),[]);
  const closeJourney=useCallback(()=>{if(selected)complete(selected.id);setSelected(null);setExpanded(false);setAutoPlay(false);requestAnimationFrame(()=>document.querySelector('textarea')?.focus())},[selected,complete]);
  useEffect(()=>{if(!mobile||!selected)return;const previous=document.activeElement;journeyFocus.current?.focus();const escape=e=>{if(e.key==='Escape')closeJourney();if(e.key==='Tab'){const nodes=[...journeyFocus.current.querySelectorAll('button:not(:disabled),select,summary')];const first=nodes[0],last=nodes.at(-1);if(e.shiftKey&&document.activeElement===first){e.preventDefault();last?.focus()}else if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first?.focus()}}};document.addEventListener('keydown',escape);return()=>{document.removeEventListener('keydown',escape);previous?.focus()}},[mobile,selected?.id,closeJourney]);
  useEffect(()=>{if(!expanded||mobile)return;const escape=e=>{if(e.key==='Escape')setExpanded(false)};document.addEventListener('keydown',escape);return()=>document.removeEventListener('keydown',escape)},[expanded,mobile]);
  const connect=async()=>{setBusy(true);setError('');try{setConnectionReviewed(false);setConnectionPlaying(!reduced);const state=await api('/session?stepwise=true',{method:'POST'});setSession(state);setSelected(null);setRevealed(new Set());pendingRequest.current=null}catch(e){setError(e.message)}finally{setBusy(false)}};
  const advanceConnection=useCallback(async()=>{
    setBusy(true);setError('');
    try{setSession(await api('/session/advance',{method:'POST'}))}
    catch(e){setError(e.message);setConnectionPlaying(false);if(e.status===401)sessionExpired()}
    finally{setBusy(false)}
  },[sessionExpired]);
  useEffect(()=>{
    if(!session||!connectionPlaying||connectionReviewed||busy)return;
    const timer=setTimeout(()=>{if(session.connected){setConnectionReviewed(true);setConnectionPlaying(false)}else advanceConnection()},1200);
    return()=>clearTimeout(timer);
  },[session?.handshake?.stage,session?.connected,connectionPlaying,connectionReviewed,busy,advanceConnection]);
  const reset=async()=>{setExpanded(false);setBusy(true);try{await api('/session',{method:'DELETE'});setSession(null);setSelected(null);setConnectionReviewed(false);setConnectionPlaying(false);setRevealed(new Set());pendingRequest.current=null;setError('');setSettings(defaults);setAlgorithm('DES');setOperation('encrypt')}catch(e){setError(e.message)}finally{setBusy(false)}};
  const send=async (text,overrides={})=>{
    setBusy(true);setError('');
    try{
      const chosenAlgorithm=overrides.algorithm||algorithm;
      const chosenOperation=overrides.operation||operation;
      let key=overrides.source_id?{}:{...settings[chosenAlgorithm]};
      if(chosenAlgorithm==='Hill'&&!overrides.source_id){const numbers=key.matrix.trim().split(/[\s,]+/).map(Number);if(numbers.length!==4||numbers.some(n=>!Number.isInteger(n)))throw new Error('Enter exactly four whole numbers for the Hill matrix.');key={K:[numbers.slice(0,2),numbers.slice(2)]}}
      const payload={text,algorithm:chosenAlgorithm,operation:chosenOperation,key,...(overrides.source_id?{source_id:overrides.source_id}:{})};
      const signature=JSON.stringify(payload);
      if(pendingRequest.current?.signature!==signature)pendingRequest.current={signature,id:crypto.randomUUID()};
      const message=await api('/messages',{method:'POST',body:JSON.stringify({...payload,request_id:pendingRequest.current.id})});
      pendingRequest.current=null;if(selected)complete(selected.id);
      setSession(s=>({...s,messages:s.messages.some(m=>m.id===message.id)?s.messages:[...s.messages,message]}));setSelected(message);setAutoPlay(!reduced);
      if(reduced)complete(message.id);return true;
    }catch(e){setError(e.message);if(e.status===401)sessionExpired();return false}finally{setBusy(false)}
  };
  const decryptResult=message=>{setOperation('decrypt');setAlgorithm(message.algo);send(message.ct,{algorithm:message.algo,operation:'decrypt',source_id:message.id})};
  const toggleObserver=async()=>{if(toggleBusy.current)return;toggleBusy.current=true;setBusy(true);setError('');try{const state=await api('/observer',{method:'PUT',body:JSON.stringify({enabled:!observer})});if(selected)complete(selected.id);setSession(state);setSelected(old=>old?state.messages.find(m=>m.id===old.id)||null:null);setAutoPlay(false)}catch(e){setError(e.message);if(e.status===401)sessionExpired()}finally{setBusy(false);toggleBusy.current=false}};
  const view=message=>{if(selected)complete(selected.id);setSelected(message);setAutoPlay(false)};
  if(booting)return <main className="boot"><span className="spinner"/>Opening secure chat…</main>;
  return <div className="app-shell"><header className="app-header"><a className="brand" href="#" onClick={e=>e.preventDefault()}><img className="brand-avatar" src="/assets/hind_avatar.png" alt="Eng. Hind"/><div><strong>Secure chat</strong><span>with Eng. Hind</span></div></a><span className={`connection ${connected?'connected':''}`}><i/>{connected?'Connected · DES key shared':session?'Exchanging session key…':'Not connected'}</span><div className="header-actions">{connected&&<button className="quiet key-exchange-button" onClick={()=>setKeyExchange(true)}>Key exchange <span>RSA</span></button>}<button className="icon-button theme-toggle" aria-label={isDark?'Switch to light mode':'Switch to dark mode'} title={isDark?'Switch to light mode':'Switch to dark mode'} onClick={()=>setTheme(isDark?'Light':'Dark')}><Icon name={isDark?'moon':'sun'}/></button>{session&&<button className="outline" disabled={busy} ref={newButton} onClick={reset}>New session</button>}</div></header>
    {!connected?<main className="welcome"><div className="welcome-inner"><img src="/assets/hind_hero.png" alt="Eng. Hind" className="hero-image"/><span className="eyebrow">A conversation in cryptography</span><h1>Hi, I’m Eng. Hind</h1><p>Choose a cipher, send a message, and see exactly how your words become ciphertext.</p>{!session&&<button className="primary connect-button" disabled={busy||!algorithms.length} onClick={connect}>{busy?<><span className="spinner"/>Creating RSA key pairs…</>:<><Icon name="lock"/>Start secure connection</>}</button>}{error&&<div className="error" role="alert">{error}</div>}
      <ConnectionSteps session={session} busy={busy} playing={connectionPlaying} onPause={()=>setConnectionPlaying(p=>!p)} onNext={()=>{setConnectionPlaying(false);advanceConnection()}} onContinue={()=>{setConnectionReviewed(true);setConnectionPlaying(false)}}/>
      <p className="education-note">A learning lab using textbook cryptography. Messages stay in your temporary server session.</p></div></main>:<main className={`workspace ${selected?'split':''} ${selected&&expanded?'visualization-expanded':''}`}><section className="chat-pane" aria-label="Conversation"><div className="chat-top"><div><span className="eyebrow">Your encryption lab</span><h1>Conversation</h1></div><label className="toggle-label"><input type="checkbox" checked={observer} disabled={busy} onChange={toggleObserver}/><span className="toggle-track"/>Eavesdropper view</label></div><div className="message-history" ref={history}>
      {!messages.length&&<div className="empty-chat"><img src="/assets/hind_hero.png" alt="Eng. Hind"/><h2>We’re connected.<br/>What shall we explore?</h2></div>}
      {messages.map(m=><React.Fragment key={m.id}><article className={`user-message ${selected?.id===m.id?'selected':''}`}><header><span className="user-avatar">You</span><div><strong>You</strong><span>{m.algo}{m.operation==='decrypt'?' · Decrypt':''}</span></div></header>{observer?<pre className="observer-cipher">{m.ct}</pre>:<><p dir="auto">{m.text}</p>{m.algo!=='Password Hashing'&&m.operation!=='decrypt'&&m.received!==m.text&&<p className="received">Received as: <span dir="auto">{m.received}</span></p>}</>}</article>{revealed.has(m.id)||observer?<CipherReply message={m} onView={view} observer={observer} onDecrypt={busy?undefined:decryptResult}/>:<div className="encryption-pending" role="status"><img src="/assets/hind_avatar.png" alt=""/><span><strong>Eng. Hind</strong>Exploring the {m.algo} {m.algo==='Password Hashing'?m.operation:m.operation==='decrypt'?'decryption':'encryption'} steps…</span><button className="quiet" onClick={()=>complete(m.id)}>Show result now</button></div>}</React.Fragment>)}<div ref={bottom}/></div>
      <Composer operation={operation} setOperation={setOperation} algorithms={algorithms} algorithm={algorithm} setAlgorithm={setAlgorithm} settings={settings} setSettings={setSettings} onSend={send} busy={busy} observer={observer} error={error}/></section>
      {selected&&<><button className="mobile-backdrop" aria-label={selected.operation==='decrypt'?'Close decryption journey':'Close encryption journey'} onClick={closeJourney}/><aside id="journey-panel" ref={journeyFocus} tabIndex="-1" className="journey-pane" role={mobile?'dialog':undefined} aria-modal={mobile?'true':undefined} aria-label={selected.operation==='decrypt'?'Decryption journey':'Encryption journey'}><Journey key={selected.id} expanded={expanded} onToggleExpand={()=>setExpanded(value=>!value)} message={selected} autoPlay={autoPlay} observer={observer} onComplete={complete} onClose={closeJourney} onSessionExpired={sessionExpired}/></aside></>}
    </main>}
    {keyExchange&&<InfoDialog title="Key exchange · RSA" onClose={()=>setKeyExchange(false)}><p>This establishes the shared DES session key. It is separate from the algorithm you choose for each message.</p><ol className="handshake"><li>Both sides generate RSA key pairs.</li><li>A random 8-byte DES key is created.</li><li>The key is encrypted with Hind’s public key.</li><li>Hind decrypts and verifies the same key.</li></ol><p className="success"><Icon name="check"/>Session key verified</p><details><summary>Public exchange data</summary><pre className="public-key">e = {session.handshake.exponent}{'\n'}n = {session.handshake.modulus}{'\n'}Encrypted session key = {session.handshake.encrypted_key}</pre></details></InfoDialog>}

  </div>
}
function InfoDialog({title,onClose,children}){const ref=useRef(null);useEffect(()=>{const previous=document.activeElement;ref.current.showModal();return()=>previous?.focus()},[]);return <dialog ref={ref} className="settings-dialog" onClose={onClose} onClick={e=>{if(e.target===ref.current)ref.current.close()}}><header><h2>{title}</h2><button className="icon-button" aria-label="Close dialog" onClick={()=>ref.current.close()}><Icon name="close"/></button></header>{children}</dialog>}
const root=document.getElementById('root');
if(root)createRoot(root).render(<App/>);
