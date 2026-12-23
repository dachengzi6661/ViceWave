from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import Path
import base64,re,json,secrets,time,threading,webbrowser,subprocess,sys,sqlite3
root=Path(__file__).resolve().parent
key=secrets.token_urlsafe(22)
state={'mode':'idle'}
stop=threading.Event()
heartbeat=time.monotonic()
worker=None

inputs={}
def list_inputs():
    import sounddevice as sd
    inputs.clear()
    for i,d in enumerate(sd.query_devices()):
        if d['max_input_channels'] and sd.query_hostapis(d['hostapi'])['name']=='MME':
            inputs[str(i)]=d['name']
    return inputs

def listen(selected):
    global state
    try:
        import radio
        def update(mode,n,pos,dbfs,police=None,npc=None):
            global state
            state=dict(mode=mode,npc=npc,police=police,n=n,pos=pos,level=round(dbfs),at=time.monotonic())
        if not stop.is_set():
            radio.live(float('inf'),update,stop,selected)
        state={'mode':'idle'}
    except Exception as e:
        state={'mode':'error','error':str(e)}

aliases={'WKTT Talk Radio':'wktt','The Wipe Talk Radio':'the-wipe','Vice City Rap Radio':'vcrr','Emotion 98.3':'emotion','Honey FM':'honey'}
def station_for(info):
    names={r.get('station') for r in json.loads(info).get('refs',[])}
    if len(names)!=1:return '',None
    name=names.pop() or ''
    slug=aliases.get(name,re.sub('[^a-z0-9]+','-',name.lower()))
    path=root/'stations'/(slug+'.webp')
    return (name,path) if path.is_file() else ('',None)

def program(n):
    with sqlite3.connect(root/'GameSub/radio/tracks.sqlite') as c:
        ident,title,duration,info=c.execute('select id,title,duration,info from tracks where n=?',(n,)).fetchone()
    with sqlite3.connect(root/'GameSub/radio/subtitles.zh-Hans.sqlite') as c:
        lines=c.execute('select a,b,zh,src from subtitle_cue where audio_id=? order by a',(ident,)).fetchall()
    station,path=station_for(info)
    logo='data:image/webp;base64,'+base64.b64encode(path.read_bytes()).decode() if path else None
    return dict(title=title,duration=duration,lines=lines,station=station,logo=logo)

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def send(self,body,mime='application/json'):
        self.send_response(200)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        if self.path=='/'+key+'/':self.send((root/'Wave.html').read_bytes(),'text/html')
        else:self.send_error(404)
    def do_POST(self):
        global heartbeat,worker,state
        if self.headers.get('Origin')!=origin or not self.path.startswith('/'+key+'/'):
            return self.send_error(403)
        cmd=self.path.split('/')[-1]
        if cmd=='devices':
            try:return self.send(json.dumps(list_inputs()).encode())
            except Exception:return self.send(b'{}')
        if cmd=='stop':stop.set()
        elif cmd.startswith('start-') and not (worker and worker.is_alive()):
            choice=cmd[6:]
            if choice!='auto' and choice not in inputs:return self.send_error(400)
            selected=None if choice=='auto' else (int(choice),inputs[choice])
            state={'mode':'连接中'}
            stop.clear()
            worker=threading.Thread(target=listen,args=(selected,),daemon=True)
            worker.start()
        elif cmd.startswith('track'):
            n=int(cmd[5:])
            if n!=state.get('n'):return self.send(b'null')
            return self.send(json.dumps(program(n)).encode())
        heartbeat=time.monotonic()
        s=state.copy()
        if 'at' in s:s['age']=time.monotonic()-s.pop('at')
        self.send(json.dumps(s).encode())

if __name__=='__main__':
    if '--self-test' in sys.argv:
        import radio
        assert (root/'Wave.html').is_file()
        assert len(list((root/'stations').glob('*.webp')))==22
        sample=program(5036)
        assert sample['station']=='WKTT Talk Radio' and sample['logo'] and sample['lines']
        radio.test(enumerate_device=False)
        if radio.ROOT.is_dir():
            probe=radio.Dispatch()
            assert probe.lookup(1)
        if not radio.NPC_ROOT.is_dir():raise RuntimeError("Missing NPC data")
        if radio.NPC_ROOT.is_dir():
            npc=radio.Dialogue()
            assert npc.info(26344)[0]==npc.info(26764)[0]=='D0001'
        sys.exit(0)
    with HTTPServer(('127.0.0.1',0),Handler) as server:
        origin='http://127.0.0.1:'+str(server.server_port)
        url=origin+'/'+key+'/'
        print(url,flush=True)
        if '--offline-qa' not in sys.argv:
            chrome=Path('C:/Program Files/Google/Chrome/Application/chrome.exe')
            if chrome.exists():subprocess.Popen([str(chrome),'--app='+url])
            else:webbrowser.open(url)
        server.timeout=.5
        try:
            while time.monotonic()-heartbeat<90:
                server.handle_request()
                if time.monotonic()-heartbeat>5:stop.set()
        finally:
            stop.set()
            if worker:worker.join(3)
