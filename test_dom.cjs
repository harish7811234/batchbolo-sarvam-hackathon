// DOM integration test (jsdom development dependency; not required by app).
const {JSDOM,VirtualConsole}=require('jsdom');const assert=require('node:assert/strict');
const {spawn}=require('node:child_process');const fs=require('node:fs'),os=require('node:os'),path=require('node:path');
(async()=>{
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'batchbolo-dom-')),port=18766,base='http://127.0.0.1:'+port;
const server=spawn('python',['app.py'],{env:{...process.env,PORT:String(port),BATCHBOLO_DB:path.join(dir,'db'),SARVAM_API_KEY:''},stdio:['ignore','pipe','inherit']});
let dom;
const wait=async(fn)=>{for(let i=0;i<100;i++){if(fn())return;await new Promise(r=>setTimeout(r,30));}throw Error('Timed out waiting for UI');};
try{
 await new Promise((resolve,reject)=>{server.stdout.once('data',resolve);server.on('error',reject);setTimeout(()=>reject(Error('Server failed')),5000).unref()});
 const html=await(await fetch(base)).text();
 const errors=[],vc=new VirtualConsole();vc.on('jsdomError',e=>errors.push(String(e)));
 dom=new JSDOM(html,{url:base,runScripts:'dangerously',virtualConsole:vc,beforeParse(w){w.fetch=(u,o)=>fetch(new URL(u,base),o);w.HTMLElement.prototype.scrollIntoView=function(){};w.confirm=()=>true;}});
 const doc=dom.window.document,el=id=>doc.getElementById(id);
 await wait(()=>el('connection').textContent.includes('Offline'));
 el('demoMode').click();await wait(()=>!el('sampleBox').hidden);
 el('demo').click();await wait(()=>!el('review').hidden);
 assert.equal(doc.querySelector('[name=kg]').value,'12.5');
 const check=doc.querySelector('[name=confirm]');check.click();assert.equal(check.checked,true);
 el('save').click();await wait(()=>el('rows').textContent.includes('BB-101'));
 assert.equal(el('rawTotal').textContent,'12.5');
 doc.querySelector('[data-stage=chips]').click();el('demo').click();await wait(()=>!el('review').hidden);
 assert.equal(doc.querySelector('[name=stage]').value,'chips');check.click();el('save').click();
 await wait(()=>el('yieldTotal').textContent==='20%');assert.equal(el('finishedTotal').textContent,'2.5');
 el('liveMode').click();await wait(()=>el('rows').textContent==='');
 assert.equal(el('rawTotal').textContent,'0');
 el('typed').value='BB-202 mango 4 kg raw';doc.querySelector('[data-stage=raw]').click();el('manual').click();await wait(()=>!el('review').hidden);
 check.click();el('save').click();await wait(()=>el('rows').textContent.includes('BB-202'));
 assert.equal(el('rawTotal').textContent,'4');assert.equal(el('rows').textContent.includes('BB-101'),false);
 assert.deepEqual(errors,[]);console.log('DOM PASS: offline mode, sample flow, checked confirmation, yield display, ledger separation, and manual entry.');
}finally{dom?.window.close();server.kill();fs.rmSync(dir,{recursive:true,force:true})}
})().catch(e=>{console.error(e);process.exitCode=1});
