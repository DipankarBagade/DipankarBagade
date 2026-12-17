"""Local-only HTTP bridge for the n8n sandbox. Synthetic data only."""
import json, os
from http.server import BaseHTTPRequestHandler, HTTPServer
from workflow import connect, process
from reliability import DeliveryError, deliver_with_retry, weekly_report
DB = os.environ.get('DEMO_DB','demo.sqlite3')
class Handler(BaseHTTPRequestHandler):
    def reply(self, status, data):
        payload=json.dumps(data).encode(); self.send_response(status)
        self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(payload)))
        self.end_headers(); self.wfile.write(payload)
    def do_POST(self):
        if self.path != '/lead': return self.reply(404,{'error':'not found'})
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=16384: raise ValueError('invalid body length')
            event=json.loads(self.rfile.read(size))
            if not isinstance(event,dict): raise ValueError('expected object')
        except (ValueError,TypeError): return self.reply(400,{'status':'invalid','reason':'invalid JSON body'})
        with connect(DB) as db:
            result=process(db,event)
        if result['status']=='queued':
            # Simulated CRM API only. No actual task or follow-up is sent.
            count=0
            def mock_crm():
                nonlocal count
                count+=1
                if event.get('simulate')=='429_once' and count==1: raise DeliveryError(429)
                if event.get('simulate')=='503_always': raise DeliveryError(503)
                return {'crm_task':'simulated','event_id':result['id']}
            result['mock_delivery']=deliver_with_retry(mock_crm,sleep=lambda _:None)
        self.reply(200,result)
    def do_GET(self):
        if self.path != '/weekly-report': return self.reply(404,{'error':'not found'})
        with connect(DB) as db:
            rows=[json.loads(r[0]) for r in db.execute('SELECT payload FROM events')]
        self.reply(200,weekly_report(rows))
if __name__=='__main__': HTTPServer(('127.0.0.1',8765),Handler).serve_forever()
