const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const {spawn}=require('node:child_process');
const fs=require('node:fs'),os=require('node:os'),path=require('node:path');
(async()=>{
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'batchbolo-v2-'));
const port=18765;
const server=spawn('python',['-c',`import app,io,base64,wave
app.sarvam=lambda *a,**k:'બેચ BB-102 કાચી કેરી 10 કિલો આવી.'
def fake(endpoint,payload,key,opener=None):
 if endpoint.startswith('/v2'):return {'choices':[{'message':{'content':'{"batch":"BB-102","fruit":"Mango","stage":"raw","kg":"10"}'}}]}
 b=io.BytesIO()
 with wave.open(b,'wb') as w:w.setparams((1,2,8000,0,'NONE','not compressed'));w.writeframes(b'\\0\\0'*8000)
 return {'audios':[base64.b64encode(b.getvalue()).decode()]}
app.sarvam_json=fake
s=app.ThreadingHTTPServer(('127.0.0.1',18765),app.Handler)
print('Ready',flush=True);s.serve_forever()`],{env:{...process.env,BATCHBOLO_DB:path.join(dir,'db'),SARVAM_API_KEY:'MOCK-ONLY'},stdio:['ignore','pipe','inherit']});
let browser;
try{
 await new Promise((res,rej)=>{server.stdout.once('data',res);server.on('error',rej);setTimeout(()=>rej(Error('Server failed')),5000).unref()});
 browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',headless:true,args:['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream']});
 const context=await browser.newContext({permissions:['microphone'],viewport:{width:390,height:844}});
 const page=await context.newPage();
 const errors=[];page.on('pageerror',e=>errors.push(String(e)));
 await page.goto('http://127.0.0.1:'+port);
 await page.getByText('Sarvam key configured',{exact:true}).waitFor();
 await page.getByRole('button',{name:'Record voice / બોલો'}).click();
 await page.waitForFunction(()=>document.getElementById('recordStatus').textContent.startsWith('Recording…'));
 await page.waitForTimeout(1100);
 await page.getByRole('button',{name:'Stop recording'}).click();
 await page.waitForFunction(()=>document.getElementById('recordStatus').textContent.startsWith('Recording ready'));
 const clip=await page.evaluate(async()=>{const b=await(await fetch(document.querySelector('#preview').src)).arrayBuffer();const v=new DataView(b);return {header:String.fromCharCode(...new Uint8Array(b.slice(0,4))),rate:v.getUint32(24,true),size:b.byteLength};});
 assert.equal(clip.header,'RIFF');assert.equal(clip.rate,16000);assert.ok(clip.size>44);
 await page.getByRole('button',{name:'Transcribe with Sarvam'}).click();
 await page.locator('#review').waitFor();
 await page.getByRole('button',{name:/Hear confirmation/}).click();
 await page.locator('#confirmAudio').waitFor();
 await page.locator('[name=confirm]').check();
 assert.equal(await page.locator('[name=confirm]').isChecked(),true);
 await page.getByRole('button',{name:/Confirm & save/}).click();
 await page.waitForFunction(()=>document.querySelector('#rows').textContent.includes('BB-102'));
 assert.equal(await page.locator('#rawTotal').textContent(),'10');
 await page.getByRole('button',{name:'Practice demo'}).click();
 await page.getByRole('button',{name:'Load synthetic sample (offline)'}).click();
 await page.locator('#review').waitFor();
 await page.locator('[name=confirm]').check();
 await page.getByRole('button',{name:/Confirm & save/}).click();
 await page.waitForFunction(()=>document.querySelector('#rows').textContent.includes('BB-101'));
 await page.getByRole('button',{name:/Finished chips/}).click();
 await page.getByRole('button',{name:'Load synthetic sample (offline)'}).click();
 await page.locator('[name=confirm]').check();
 await page.getByRole('button',{name:/Confirm & save/}).click();
 await page.waitForFunction(()=>document.getElementById('yieldTotal').textContent==='20%');
 assert.equal(await page.locator('#rawTotal').textContent(),'12.5');
 assert.equal(await page.locator('#finishedTotal').textContent(),'2.5');
 assert.ok(!(await page.locator('#rows').textContent()).includes('BB-102'));
 const csv=await page.request.get('http://127.0.0.1:'+port+'/api/export?mode=demo');assert.ok((await csv.text()).includes('SYNTHETIC'));
 await page.getByRole('button',{name:'Real ledger',exact:true}).click();
 await page.waitForFunction(()=>document.querySelector('#rows').textContent.includes('BB-102'));
 assert.ok(!(await page.locator('#rows').textContent()).includes('BB-101'));
 for(const width of [320,390,768,1280]){
   await page.setViewportSize({width,height:900});
   assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth), 'horizontal overflow at '+width);
 }
 if(process.env.BATCHBOLO_SCREENSHOT){await page.getByRole('button',{name:'Practice demo'}).click();await page.waitForFunction(()=>document.getElementById('yieldTotal').textContent==='20%');await page.screenshot({path:process.env.BATCHBOLO_SCREENSHOT,fullPage:true});}
 assert.deepEqual(errors,[]);
 console.log('Chromium PASS (mock APIs): mic → 16kHz WAV → transcript → voice readback → human confirm → ledger → separate sample yield → CSV; responsive 320/390/768/1280 px.');
}finally{if(browser)await browser.close();server.kill();fs.rmSync(dir,{recursive:true,force:true});}
})().catch(e=>{console.error(e);process.exitCode=1});
