import sys,os,time,sqlite3,argparse,queue
from pathlib import Path
root=Path(__file__).resolve().parent

import numpy as np
from scipy.signal import resample_poly
from vendor.landmark import Analyzer,landmarks2hashes
import sounddevice as sd
from collections import Counter
from timeline import Timeline
from dialogue import Dialogue,NPC_ROOT
from dispatch import Dispatch,ROOT
db=root/'GameSub/radio'
def connect(name):
    return sqlite3.connect((db/name).as_uri()+'?mode=ro',uri=True)
tracks=connect('tracks.sqlite')
durations=dict(tracks.execute("select n,duration from tracks"))
subs=connect('subtitles.zh-Hans.sqlite')
an=Analyzer(70)
rate=11025
step=256/rate
def load(k):return np.load(db/('postings.'+k+'.npy'),mmap_mode='r')
off,packed=load('offsets'),load('packed')
assert len(packed)==off[-1]==9143977
def marks(x):
    return {(int(t),int(h)) for s in (0,128) for t,h in landmarks2hashes(an.peaks2landmarks(an.find_peaks(x[s:],rate)))}
def match(q,extra=None):
    votes=Counter()
    for t,h in sorted(q):
        a,b=map(int,off[h:h+2])
        if b-a>240:continue
        for v in packed[a:b].tolist():
            votes[v>>19,(v&524287)-t]+=1
        if extra:
            for f in extra.get(h,[]):votes[6000,f-t]+=1
    scores=Counter()
    for (n,f),v in votes.items():
        for d in (f-1,f,f+1):scores[n,d]+=v
    if not scores:return 0,0,0,0
    (n,f),v=scores.most_common(1)[0]
    other=max((c for (k,j),c in scores.items() if k!=n or abs(j-f)>5),default=0)
    return n,f*step,v,other
def strong(m):return m[2]>=9 and m[2]>=1.55*m[3]
def describe(n,pos):
    ident,title=tracks.execute('select id,title from tracks where n=?',(n,)).fetchone()
    line=subs.execute('select zh from subtitle_cue where audio_id=? and a<=? and b>=? limit 1',(ident,pos,pos)).fetchone()
    return f'{title} [{pos:.1f}s] '+((line[0] or '') if line else '')
def device():
    ids=[i for i,d in enumerate(sd.query_devices()) if d['max_input_channels'] and sd.query_hostapis(d['hostapi'])['name']=='MME' and ('麦克风阵列' in d['name'] or 'microphone array' in d['name'].lower()) and ('英特尔' in d['name'] or 'intel' in d['name'].lower()) and 'hecate' not in d['name'].lower()]
    if len(ids)!=1:raise RuntimeError('未唯一找到内置 Intel 麦克风阵列，已停止。')
    return ids[0]
def test(enumerate_device=True):
    if enumerate_device:print('设备枚举（不开麦）',sd.query_devices(device())['name'])
    # Independent database lookup with known cue and position.
    ident,a,b= subs.execute('select audio_id,a,b from subtitle_cue where b-a>3 and a>4 and length(zh)>3 limit 1').fetchone()
    n=tracks.execute('select n from tracks where id=?',(ident,)).fetchone()[0]
    start=round(((a+b)/2-2.35)/step)
    p=np.flatnonzero((packed>>19==n)&((packed&524287)>=start)&((packed&524287)<start+90))
    q={(int(packed[i]&524287)-start,int(h)) for i,h in zip(p,np.searchsorted(off,p,side='right')-1)}
    m=match(q);print('库内回查',m,describe(m[0],m[1]+2.35))
    assert strong(m) and m[0]==n and abs(m[1]-start*step)<.06
    rng=np.random.default_rng(42)
    y=rng.standard_normal(6*rate).astype('f')*.05
    ref={}
    for t,h in marks(y):ref.setdefault(h,[]).append(t)
    z=y[rate:rate+round(rate*2.35)]
    for noise in (0,.005,.015):
        x=resample_poly(resample_poly(z,4,1)+rng.normal(0,noise,len(z)*4),1,4)
        q=marks(x)
        m=match(q,ref);print('模拟噪声',noise,m)
        assert m[0]==6000 and strong(m) and abs(m[1]-1)<.06
        assert not strong(match(q))
    print('自测通过')
def live(seconds,update=None,stop=None,selected=None):
    idx,selected_name=(device(),None) if selected is None else selected
    if selected is not None and sd.query_devices(idx)['name']!=selected_name:
        raise RuntimeError('输入设备已变更，请刷新页面重新选择。')
    print('输入',sd.query_devices(idx)['name'],flush=True)
    dialogue=Dialogue() if NPC_ROOT.is_dir() else None
    dispatch=Dispatch() if ROOT.is_dir() else None
    clock=Timeline(); states=Counter(); elapsed=0
    chunks=queue.Queue(6)
    def callback(data,frames,stamp,status):
        if chunks.full():
            chunks.get_nowait();status=True
        chunks.put_nowait((stamp.inputBufferAdcTime,data[:,0].copy(),bool(status)))
    buf=np.empty(0,'f');prev=None;last=None;hits=total=gaps=0;levels=[];cost=[]
    with sd.InputStream(device=idx,channels=1,samplerate=44100,blocksize=22050,dtype='float32',callback=callback):
        begin=time.perf_counter()
        while time.perf_counter()-begin<seconds and not (stop and stop.is_set()):
            stamp,x,bad=chunks.get(timeout=3)
            if bad or (last is not None and stamp>0 and abs(stamp-last-.5)>.15):
                buf=np.empty(0,'f');prev=None;gaps+=1;clock=Timeline()
                if dispatch:dispatch.reset()
                if dialogue:dialogue.reset()
            last=stamp
            elapsed+=len(x)/44100
            dbfs=20*np.log10(max(1e-8,float(np.sqrt(np.mean(x*x)))))
            levels.append(dbfs)
            buf=np.concatenate((buf,x))[-103636:]
            if len(buf)<103636:continue
            t=time.perf_counter()
            q=marks(resample_poly(buf,1,4)) if dbfs>-65 else set()
            m=match(q) if q else (0,0,0,0)
            police=dispatch.update(q,elapsed) if dispatch else None
            n,start,v,runner=m
            ok=strong(m) and prev and prev[0]==n and abs(start-prev[1]-.5)<.2
            prev=m if strong(m) else None
            total+=1
            if ok:hits+=1
            hit=(n,start+len(buf)/44100,durations[n]) if prev else None
            state,track,pos=clock.update(elapsed,hit,dbfs<=-65)
            states[state]+=1
            npc=dialogue.update(q,elapsed) if dialogue else []
            if update:update(state,track,pos,dbfs,police,npc)
            msg=state if update or track is None else state+' '+describe(track,pos)
            cost.append((time.perf_counter()-t)*1000)
            if not update:print(f'{t-begin:5.1f}s  {dbfs:5.1f} dBFS  票 {v}/{runner}  {msg}',flush=True)
    if not total:return
    print(f"时间轴有效 {total-states['搜索']-states['待确认']}/{total} | 推算 {states['推算']} | 校准 {states['校准']} | 切台 {states['切台']} | 跳转 {states['跳转']}")
    print(f'连续指纹确认窗口 {hits}/{total} | 中位电平 {np.median(levels):.1f} dBFS | 中位处理耗时 {np.median(cost):.1f} ms | 输入异常 {gaps}')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--listen',type=int,choices=range(5,301),metavar='5-300')
    args=parser.parse_args()
    if args.listen:live(args.listen)
    else:test()


