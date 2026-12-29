import base64, io, json, os, tempfile, threading, unittest, urllib.error, urllib.request, wave
from pathlib import Path
from unittest.mock import patch
import app

def wav(seconds=1):
    b=io.BytesIO()
    with wave.open(b,'wb') as w:
        w.setparams((1,2,16000,0,'NONE','not compressed')); w.writeframes(b'\x00\x00'*int(seconds*16000))
    return b.getvalue()

class Integration(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/'db.sqlite3'
        self.patch=patch.object(app,'DB',self.path);self.patch.start()
        self.key=patch.dict(os.environ,{'SARVAM_API_KEY':''});self.key.start()
        app.DRAFTS.clear()
        self.server=app.ThreadingHTTPServer(('127.0.0.1',0),app.Handler)
        self.worker=threading.Thread(target=self.server.serve_forever,daemon=True);self.worker.start()
    def tearDown(self):
        self.server.shutdown();self.worker.join();self.server.server_close();self.key.stop();self.patch.stop();self.tmp.cleanup()
    def call(self,path,data=None,origin=None):
        headers={}
        if isinstance(data,dict):data=json.dumps(data).encode();headers['Content-Type']='application/json'
        elif isinstance(data,bytes):headers['Content-Type']='audio/wav'
        if origin:headers['Origin']=origin
        req=urllib.request.Request(f'http://127.0.0.1:{self.server.server_port}'+path,data,headers)
        try:
            with urllib.request.urlopen(req,timeout=5) as r:return r.status,r.read()
        except urllib.error.HTTPError as e:return e.code,e.read()
    def demo(self,stage):return json.loads(self.call('/api/demo',{'stage':stage})[1])
    def save(self,draft,**kwargs):return self.call('/api/save',{**draft,'confirm':True,**kwargs})
    def test_ledger_yield_and_separation(self):
        raw=self.demo('raw');chips=self.demo('chips');powder=self.demo('powder');waste=self.demo('waste')
        self.assertEqual(self.save(chips)[0],400)
        self.assertEqual(self.save(raw,confirm=False)[0],400)
        self.assertEqual(self.save(raw)[0],201)
        self.assertEqual(self.save(raw)[0],400)
        self.assertEqual(self.save(chips,kg='15')[0],400)
        self.assertEqual(self.save(chips,fruit='Apple')[0],400)
        self.assertEqual(self.save(chips)[0],201)
        self.assertEqual(self.save(powder)[0],201)
        self.assertEqual(self.save(waste)[0],201)
        d=json.loads(self.call('/api/ledger?mode=demo')[1])
        self.assertEqual(d['totals']['raw'],12500);self.assertEqual(d['totals']['finished'],3000)
        self.assertEqual(d['totals']['yield'],24);self.assertEqual(d['totals']['unallocated'],9250)
        self.assertEqual(len(d['records']),4)
        self.assertEqual(json.loads(self.call('/api/ledger')[1])['records'],[])
        self.assertIn(b'SYNTHETIC',self.call('/api/export?mode=demo')[1]);self.assertNotIn(b'Mango',self.call('/api/export')[1])
        self.assertEqual(self.save(self.demo('raw'))[0],409)
    def test_manual_and_csrf(self):
        self.assertEqual(self.call('/api/manual?stage=raw',{'text':'BB-102 mango 4 kg','demo':False},origin='https://evil.example')[0],403)
        d=json.loads(self.call('/api/manual?stage=raw',{'text':'BB-102 mango 4 kg','demo':False})[1])
        self.assertEqual(self.save(d,kg='૪.૨')[0],201)
        self.assertEqual(json.loads(self.call('/api/ledger')[1])['totals']['raw'],4200)
        self.assertEqual(self.call('/api/transcribe',wav())[0],503)
    def test_live_pipeline_mock(self):
        with patch.dict(os.environ,{'SARVAM_API_KEY':'dummy-test'}),patch.object(app,'sarvam',return_value='BB-103, કાચી કેરી 12.5 કિલો આવી.') as stt,patch.object(app,'sarvam_json',side_effect=[
            {'choices':[{'message':{'content':'{"batch":"BB-103","fruit":"Mango","stage":"raw","kg":"12.5"}'}}]},
            {'audios':[base64.b64encode(wav()).decode()]}]):
            self.assertEqual(self.call('/api/transcribe',wav(31))[0],400)
            status,raw=self.call('/api/transcribe?stage=raw&language=gu-IN',wav())
            self.assertEqual(status,200);d=json.loads(raw);self.assertEqual(d['extraction'],'sarvam')
            self.assertEqual(d['source'],'Sarvam voice');self.assertEqual(stt.call_args.args[2],'gu-IN')
            self.assertEqual(self.call('/api/readback',d)[0],200)
            self.assertEqual(self.save(d)[0],201)
            self.assertEqual(json.loads(self.call('/api/ledger')[1])['totals']['raw'],12500)
    def test_failed_model_fallback(self):
        with patch.object(app,'sarvam_json',side_effect=OSError()):
            fields,source=app.extract_fields('BB-૧૦૧, કેરી, સાડા બાર કિલો','raw','fake')
            self.assertEqual(source,'local-fallback');self.assertEqual(fields['kg'],'12.5')
        self.assertEqual(app.parse_note('BB-101 3 kg and 4 kg mango')['kg'],'')
    def test_request_contracts(self):
        def stt(req,timeout):
            self.assertEqual(req.full_url,'https://api.sarvam.ai/speech-to-text')
            self.assertIn(b'saaras:v4',req.data);self.assertIn(b'gu-IN',req.data)
            self.assertEqual(req.get_header('Api-subscription-key'),'fake')
            return io.BytesIO(b'{"transcript":"BB-101 mango 1 kg"}')
        self.assertIn('mango',app.sarvam(wav(),'fake','gu-IN',stt))
        def chat(req,timeout):
            self.assertEqual(req.full_url,'https://api.sarvam.ai/v2/chat/completions')
            d=json.loads(req.data);self.assertEqual(d['model'],'sarvam-105b-conversations')
            self.assertEqual(d['response_format']['type'],'json_object')
            return io.BytesIO(json.dumps({'choices':[{'message':{'content':json.dumps({'batch':'BB-101','fruit':'Mango','stage':'raw','kg':'999'})}}]}).encode())
        d,src=app.extract_fields('BB-101 Mango raw 1 kg','raw','fake',chat)
        self.assertEqual(d['kg'],'');self.assertEqual(src,'sarvam')

if __name__=='__main__':unittest.main(verbosity=2)
