import React from 'react';
import { describe, test, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor, within, fireEvent } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { App } from './main.jsx';

const algorithms=[{name:'AES',group:'Modern',note:'AES-128'},{name:'Password Hashing',group:'Password security',note:'One-way PBKDF2'},{name:'DES',group:'Modern',note:'Real block cipher'},{name:'Vernam',group:'Substitution',note:'One-time pad'},{name:'Hill',group:'Substitution',note:'Matrix cipher'}];
let messages,observer,sendCount,frameRequests,frameFailures,fresh,handshakeStage;
const base={connected:true,handshake:{exponent:'65537',modulus:'ABCD',encrypted_key:'1122',verified:true}};
function snapshot(){return {...base,connected:handshakeStage===4,handshake:{...base.handshake,stage:handshakeStage,student_modulus:'DCBA',shared_key:handshakeStage>=2?'0123456789ABCDEF':undefined,recovered_key:handshakeStage===4?'0123456789ABCDEF':undefined},observer,messages:messages.map(m=>observer?{id:m.id,algo:m.algo,ct:m.ct,operation:m.operation,request_id:m.request_id}:m)}}
beforeEach(()=>{
 messages=[];observer=false;sendCount=0;frameRequests=0;frameFailures=false;fresh=false;handshakeStage=4;
 global.fetch=vi.fn(async(url,options={})=>{
  let data,status=200;const path=String(url).replace('/api','');
  if(path==='/algorithms')data=algorithms;
  else if(path==='/session?stepwise=true'&&options.method==='POST'){fresh=false;handshakeStage=1;data=snapshot()}
  else if(path==='/session/advance'){handshakeStage++;data=snapshot()}
  else if(path==='/session'&&fresh){status=401;data={detail:'No session'}}
  else if(path==='/session'&&options.method==='POST'){messages=[];observer=false;data=snapshot()}
  else if(path==='/session'&&options.method==='DELETE'){messages=[];data={connected:false}}
  else if(path==='/session')data=snapshot();
  else if(path==='/observer'){observer=JSON.parse(options.body).enabled;data=snapshot()}
  else if(path==='/messages'){
   sendCount++;const payload=JSON.parse(options.body);
   if(payload.text==='error'){status=400;data={detail:'Invalid message'}}
   else {const m={id:`m${messages.length+1}`,algo:payload.algorithm,operation:payload.operation||'encrypt',text:payload.text,received:payload.operation==='decrypt'?'RECOVERED PLAINTEXT':payload.text.toUpperCase(),result:payload.algorithm==='Password Hashing'?'SAVED-HASH-RESULT':payload.operation==='decrypt'?'RECOVERED PLAINTEXT':undefined,ct:payload.operation==='decrypt'?payload.text:`ACTUAL-CIPHER-${messages.length+1}`,request_id:payload.request_id};messages.push(m);data=m}
  } else if(path.includes('/journey'))data={stages:['1 · Input','2 · Encrypt','3 · Decrypt'],loop:1,final:1,n_steps:2,parts:1,part_label:'Block',step_label:'Round',part:0};
  else if(path.includes('/frame')){frameRequests++;if(frameFailures){status=503;data={detail:'Frame unavailable'}}else data={input:'ABC',operation:'Real XOR operation',output:'CIPHER',html:messages.find(m=>path.includes(m.id))?.algo==='Hill'?'<div class="matrow"><table class="mat"><tbody><tr><td>3</td><td>3</td></tr><tr><td>2</td><td>5</td></tr></tbody></table></div>':'<div class="formula">A → C</div><img src=x onerror="alert(1)"><script>alert(1)</script>'}}
  else throw new Error(`Unhandled API ${url}`);
  return {ok:status<400,status,json:async()=>data};
 });
});
async function ready(){render(<App/>);await screen.findByRole('textbox',{name:'Message to Eng. Hind'});return userEvent.setup()}
async function send(user,text='Hello Hind'){
 await user.type(screen.getByRole('textbox',{name:'Message to Eng. Hind'}),text);
 await user.click(screen.getByRole('button',{name:'Encrypt & Send'}));
 await screen.findByRole('heading',{name:'Encryption journey'});
 await screen.findByText('Real XOR operation');
}

describe('React encryption chat',()=>{
 test('password hashing offers hash and verify with no decrypt-result action',async()=>{
  const user=await ready();
  await user.selectOptions(screen.getByRole('combobox',{name:'Message encryption algorithm'}),'Password Hashing');
  expect(screen.getByRole('button',{name:'Hash',exact:true}).getAttribute('aria-pressed')).toBe('true');
  expect(screen.queryByRole('button',{name:'Decrypt',exact:true})).toBeNull();
  await user.type(screen.getByRole('textbox',{name:'Message to Eng. Hind'}),'sample');
  await user.click(screen.getByRole('button',{name:'Hash password'}));
  await screen.findByRole('heading',{name:'Password hashing journey'});
  await user.click(screen.getByRole('button',{name:'Finish & show password reply'}));
  expect(screen.queryByRole('button',{name:'Decrypt this result'})).toBeNull();
  await user.click(screen.getByRole('button',{name:'Verify',exact:true}));
  await user.click(screen.getByRole('button',{name:'Key settings'}));
  await user.type(screen.getByLabelText('Stored password hash'),'stored-hash');
  await user.click(screen.getByRole('button',{name:'Done'}));
  await user.type(screen.getByRole('textbox',{name:'Message to Eng. Hind'}),'candidate');
  await user.click(screen.getByRole('button',{name:'Verify password'}));
  await waitFor(()=>expect(sendCount).toBe(2));
  const payload=JSON.parse(fetch.mock.calls.filter(([url])=>url==='/api/messages').at(-1)[1].body);
  expect(payload.operation).toBe('verify');expect(payload.key.encoded).toBe('stored-hash');
 });

 test('sends once, returns the same ciphertext as Hind, and preserves progress during theme changes',async()=>{
  const user=await ready();await send(user);
  expect(sendCount).toBe(1);
  await user.click(screen.getByRole('button',{name:'Pause'}));
  await user.click(screen.getByRole('button',{name:'Next step'}));
  await screen.findByText('Step 2 of 4');
  await user.click(screen.getByRole('button',{name:'Switch to dark mode'}));
  expect(document.querySelector('.brand-avatar').getAttribute('src')).toBe('/assets/hind_avatar.png');
  expect(screen.queryByRole('combobox',{name:'Theme'})).toBeNull();
  expect(document.documentElement.dataset.theme).toBe('dark');
  expect(localStorage.getItem('hind-theme')).toBe('Dark');
  expect(screen.getByText('Step 2 of 4')).toBeTruthy();
  await user.click(screen.getByRole('button',{name:'Finish & show encrypted reply'}));
  const reply=screen.getByText('Encrypted message · DES').closest('article');
  expect(within(reply).getByText('ACTUAL-CIPHER-1')).toBeTruthy();
  expect(within(reply).getByText('Show encryption steps')).toBeTruthy();
  expect(sendCount).toBe(1);
  expect(screen.getByRole('textbox',{name:'Message to Eng. Hind'}).value).toBe('');
 });
 test('algorithm switching preserves previous messages and replay never calls encryption again',async()=>{
  const user=await ready();await send(user,'First message');
  await user.click(screen.getByRole('button',{name:'Finish & show encrypted reply'}));
  await user.selectOptions(screen.getByRole('combobox',{name:'Message encryption algorithm'}),'Vernam');
  await send(user,'Second message');
  await user.click(screen.getByRole('button',{name:'Finish & show encrypted reply'}));
  const first=screen.getByText('Encrypted message · DES').closest('article');
  await user.click(within(first).getByRole('button',{name:'Show encryption steps'}));
  await screen.findByText('Real XOR operation');
  await user.click(screen.getByRole('button',{name:'Replay'}));
  expect(sendCount).toBe(2);
  expect(screen.getByText('Encrypted message · DES')).toBeTruthy();
  expect(screen.getByText('Encrypted message · Vernam')).toBeTruthy();
  expect(screen.getByRole('combobox',{name:'Message encryption algorithm'}).value).toBe('Vernam');
 });
 test('observer mode removes private content, composer, settings and steps from the rendered UI',async()=>{
  const user=await ready();await send(user,'SECRET MESSAGE');
  await user.click(screen.getByRole('checkbox',{name:'Eavesdropper view'}));
  await screen.findByText('What the network can see');
  expect(screen.queryByRole('textbox',{name:'Message to Eng. Hind'})).toBeNull();
  expect(screen.queryByText('SECRET MESSAGE')).toBeNull();
  expect(screen.queryByText('Real XOR operation')).toBeNull();
  expect(screen.queryByRole('button',{name:'Key settings'})).toBeNull();
  const count=frameRequests;
  await user.click(screen.getByRole('button',{name:'Switch to dark mode'}));
  await user.click(screen.getByRole('button',{name:'Switch to light mode'}));
  expect(frameRequests).toBe(count);
  await user.click(screen.getByRole('checkbox',{name:'Eavesdropper view'}));
  await screen.findByRole('textbox',{name:'Message to Eng. Hind'});
  expect(screen.getAllByText('SECRET MESSAGE').length).toBeGreaterThan(0);
 });
 test('sanitizes legacy diagrams, keeps invalid message drafts, and clears session on reset',async()=>{
  const user=await ready();await send(user);
  const detailed=screen.getByRole('region',{name:'Detailed encryption calculation'});
  expect(detailed.closest('details')).toBeNull();
  expect(document.querySelector('.trace img')).toBeNull();
  expect(document.querySelector('.trace script')).toBeNull();
  expect(document.querySelector('.trace .formula')).toBeTruthy();
  await user.type(screen.getByRole('textbox',{name:'Message to Eng. Hind'}),'error');
  await user.click(screen.getByRole('button',{name:'Encrypt & Send'}));
  await screen.findByText('Invalid message');
  expect(screen.getByRole('textbox',{name:'Message to Eng. Hind'}).value).toBe('error');
  await user.click(screen.getByRole('button',{name:'New session'}));
  await screen.findByRole('button',{name:'Start secure connection'});
  expect(screen.queryByText('Encrypted message · DES')).toBeNull();
 });
 test('restores server conversation on reload and uses accessible mobile dialog',async()=>{
  messages.push({id:'saved',algo:'DES',ct:'SAVED-CIPHER',text:'Saved message',received:'Saved message',request_id:'r1'});
  window.matchMedia=vi.fn(query=>({matches:query.includes('max-width'),addEventListener:vi.fn(),removeEventListener:vi.fn()}));
  const user=await ready();
  expect(screen.getByText('SAVED-CIPHER')).toBeTruthy();
  await user.click(screen.getByRole('button',{name:'Show encryption steps'}));
  const dialog=await screen.findByRole('dialog',{name:'Encryption journey'});
  expect(dialog.getAttribute('aria-modal')).toBe('true');
  fireEvent.keyDown(document,{key:'Escape'});
  await waitFor(()=>expect(screen.queryByRole('dialog',{name:'Encryption journey'})).toBeNull());
 });
 test('shows matrix diagrams immediately without opening a disclosure',async()=>{
  const user=await ready();
  await user.selectOptions(screen.getByRole('combobox',{name:'Message encryption algorithm'}),'Hill');
  await send(user,'Hello Hind');
  const region=screen.getByRole('region',{name:'Detailed encryption calculation'});
  expect(within(region).getByRole('table')).toBeTruthy();
  expect(region.closest('details')).toBeNull();
 });
 test('shows the real connection steps before opening chat',async()=>{
  fresh=true;render(<App/>);const user=userEvent.setup();
  await screen.findByRole('heading',{name:'Establishing a shared key'});
  expect(screen.getByText('Both sides create RSA key pairs')).toBeTruthy();
  expect(screen.queryByRole('textbox',{name:'Message to Eng. Hind'})).toBeNull();
  await user.click(screen.getByRole('button',{name:'Start secure connection'}));
  await screen.findByText('1 of 4 steps complete');
  await user.click(screen.getByRole('button',{name:'Pause walkthrough'}));
  await user.click(screen.getByRole('button',{name:'Next connection step'}));
  await screen.findByText('2 of 4 steps complete');
  expect(screen.getByText('DES key = 0123456789ABCDEF')).toBeTruthy();
  expect(screen.queryByRole('textbox',{name:'Message to Eng. Hind'})).toBeNull();
  await user.click(screen.getByRole('button',{name:'Next connection step'}));
  await screen.findByText('3 of 4 steps complete');
  await user.click(screen.getByRole('button',{name:'Next connection step'}));
  await screen.findByText('Key exchange complete');
  await user.click(screen.getByRole('button',{name:'Continue to chat'}));
  await screen.findByRole('textbox',{name:'Message to Eng. Hind'});
 });
 test('expands and restores the visualization without changing playback or encryption',async()=>{
  const user=await ready();await send(user);
  await user.click(screen.getByRole('button',{name:'Pause'}));
  await user.click(screen.getByRole('button',{name:'Next step'}));
  await screen.findByText('Step 2 of 4');
  const count=frameRequests;
  await user.click(screen.getByRole('button',{name:'Expand visualization'}));
  expect(document.querySelector('.workspace').classList.contains('visualization-expanded')).toBe(true);
  expect(screen.getByRole('button',{name:'Restore visualization'}).getAttribute('aria-expanded')).toBe('true');
  expect(screen.getByText('Step 2 of 4')).toBeTruthy();
  expect(frameRequests).toBe(count);
  await user.click(screen.getByRole('button',{name:'Restore visualization'}));
  expect(document.querySelector('.workspace').classList.contains('visualization-expanded')).toBe(false);
  expect(screen.getByText('Step 2 of 4')).toBeTruthy();
  expect(sendCount).toBe(1);
 });
 test('decrypts a saved result with its original configuration and shows plaintext only in normal mode',async()=>{
  const user=await ready();await send(user,'Original');
  await user.click(screen.getByRole('button',{name:'Finish & show encrypted reply'}));
  await user.click(screen.getByRole('button',{name:'Decrypt this result'}));
  await screen.findByRole('heading',{name:'Decryption journey'});
  const sends=fetch.mock.calls.filter(([url])=>url==='/api/messages');
  const payload=JSON.parse(sends.at(-1)[1].body);
  expect(payload.operation).toBe('decrypt');expect(payload.source_id).toBe('m1');
  expect(payload.text).toBe('ACTUAL-CIPHER-1');
  await user.click(screen.getByRole('button',{name:'Finish & show decrypted reply'}));
  const reply=screen.getByText('Decrypted message · DES').closest('article');
  expect(within(reply).getByText('RECOVERED PLAINTEXT')).toBeTruthy();
  expect(within(reply).getByRole('button',{name:'Show decryption steps'})).toBeTruthy();
  expect(within(reply).getByRole('button',{name:'Copy plaintext'})).toBeTruthy();
  await user.click(screen.getByRole('checkbox',{name:'Eavesdropper view'}));
  await screen.findByText('What the network can see');
  expect(screen.queryByText('RECOVERED PLAINTEXT')).toBeNull();
 });
 test('manual decrypt mode exposes the required IV or original pad and sends the selected operation',async()=>{
  const user=await ready();
  await user.click(screen.getByRole('button',{name:'Decrypt',exact:true}));
  await user.click(screen.getByRole('button',{name:'Key settings'}));
  const iv=screen.getByLabelText('Original IV (16 hex characters)');
  await user.type(iv,'0123456789ABCDEF');
  await user.click(screen.getByRole('button',{name:'Done'}));
  await user.type(screen.getByRole('textbox',{name:'Message to Eng. Hind'}),'0011223344556677');
  await user.click(screen.getByRole('button',{name:'Decrypt & Send'}));
  await screen.findByRole('heading',{name:'Decryption journey'});
  const payload=JSON.parse(fetch.mock.calls.filter(([url])=>url==='/api/messages').at(-1)[1].body);
  expect(payload.operation).toBe('decrypt');expect(payload.key.iv).toBe('0123456789ABCDEF');
  await user.selectOptions(screen.getByRole('combobox',{name:'Message decryption algorithm'}),'Vernam');
  await user.click(screen.getByRole('button',{name:'Key settings'}));
  expect(screen.getByLabelText('Original one-time pad (hex)')).toBeTruthy();
 });
 test('automatic playback completes with an encrypted reply without a second send',async()=>{
  const user=await ready();await send(user);
  await screen.findByText('Encrypted message · DES',{}, {timeout:6000});
  expect(sendCount).toBe(1);
 });
});
