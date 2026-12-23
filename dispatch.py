"""Optional on-disk police landmark index. No police data is loaded into the radio package."""
import sys,sqlite3
from pathlib import Path
import numpy as np
ROOT=(Path(sys.executable) if getattr(sys,'frozen',False) else Path(__file__)).resolve().parent/'Police'
FRAME=256/11025

class Dispatch:
    def __init__(self,root=ROOT):
        self.off=np.load(root/'offsets.npy',mmap_mode='r')
        self.rows=np.load(root/'packed.npy',mmap_mode='r')
        assert self.off.shape==(1048577,) and len(self.rows)==self.off[-1]==181680987
        self.tracks=sqlite3.connect((root/'tracks.sqlite').as_uri()+'?mode=ro',uri=True)
        self.subs=sqlite3.connect((root/'subtitles.zh-Hans.sqlite').as_uri()+'?mode=ro',uri=True)
        self.reset()
    def reset(self):
        self.pending=self.current=None
        self.until=0
    def lookup(self,n):
        row=self.tracks.execute('select canonical_source_id from reference_sources where n=?',(int(n),)).fetchone()
        if not row:return None
        lines=self.subs.execute('select zh,src from subtitle_cue where audio_id=? order by a',row).fetchall()
        if not lines:return None
        return dict(id=row[0],zh=' '.join(z or '' for z,e in lines),en=' '.join(e or '' for z,e in lines))
    def rank(self,q,cap=1000):
        if len(q)<10:return
        times,h=np.array(sorted(q),dtype=np.int64).T
        start=self.off[h].astype(np.int64)
        counts=self.off[h+1].astype(np.int64)-start
        counts[counts>cap]=0
        idx=np.repeat(np.arange(len(h)),counts)
        if len(idx)<10:return
        offsets=start-np.cumsum(counts)+counts
        p=self.rows[np.arange(len(idx))+offsets[idx]].astype(np.int64)
        # Separate track ids by 2048 bins to allow negative relative offsets.
        keys=((p>>10)<<11)+(p&1023)-times[idx]+512
        keys_order=np.argsort(keys,kind='quicksort')
        k=keys[keys_order]
        # Three consecutive bins within one track vote for a common time.
        if len(k)<10:return
        near=np.flatnonzero(k[9:]-k[:-9]<=2)
        if not len(near):return
        best={}
        for i in np.unique(k[near]):
            lo,hi=np.searchsorted(k,[i,i+3])
            track=int(i>>11)
            if track not in best or hi-lo>best[track][0]:
                best[track]=(int(hi-lo),int((i&2047)-511),idx[keys_order[lo:hi]])
        ranks=sorted(best,key=lambda n:best[n][0],reverse=True)
        return [(n,best[n][1]*FRAME,best[n][0],best[n][2],times,h) for n in ranks[:6]]
    def candidate(self,q):
        ranked=self.rank(q)
        if not ranked:return
        n,delta,votes,which,times,h=ranked[0]
        runner=ranked[1][2] if len(ranked)>1 else 0
        if votes<1.4*runner or len(np.unique(h[which]))<8:return
        support=times[which]
        if support.max()<48 or np.ptp(support)<8:return
        return n,delta,votes
    def update(self,q,t):
        hit=self.candidate(q)
        prev=self.pending;self.pending=None
        if hit:
            n,offset,votes=hit
            anchor=t-2.35-offset
            self.pending=(n,anchor)
            agreed=prev and prev[0]==n and abs(prev[1]-anchor)<.16
            if agreed or votes>=19:
                item=self.lookup(n)
                if item and (item['zh'] or item['en']):
                    if not self.current or self.current['id']!=item['id']:
                        self.current=item
                        self.until=t+min(5.5,max(2.5,len(item['zh'])/7))
                    else:self.until=max(self.until,t+1.6)
        if t>=self.until:self.current=None
        return self.current
