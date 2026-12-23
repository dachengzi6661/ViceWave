"""Match simultaneous NPC clips independently, retaining only confirmed dialogue groups."""
import json, sqlite3
from pathlib import Path
import numpy as np
from dispatch import Dispatch
NPC_ROOT=Path(__file__).resolve().parent/'GameSub/npc'

class Dialogue:
    rank=Dispatch.rank
    def __init__(self,root=NPC_ROOT):
        self.off=np.load(root/'npc.postings.offsets.npy',mmap_mode='r')
        self.rows=np.load(root/'npc.postings.packed.npy',mmap_mode='r')
        assert self.off.shape==(1048577,) and self.off[-1]==len(self.rows)==17937521
        self.tracks=sqlite3.connect((root/'fingerprints.sqlite').as_uri()+'?mode=ro',uri=True)
        self.subs=sqlite3.connect((root/'subtitles.zh-Hans.sqlite').as_uri()+'?mode=ro',uri=True)
        self.reset()
    def reset(self):
        self.pending={}
        self.groups={}
    def info(self,n):
        ident,meta=self.tracks.execute('select id,info from tracks where n=?',(int(n),)).fetchone()
        group=json.loads(meta).get('canonical_group') or ident
        lines=self.subs.execute('select a,b,zh,src from subtitle_cue where audio_id=? order by a',(ident,)).fetchall()
        return group,lines
    def update(self,q,t):
        prev=self.pending
        self.pending={}
        used=set()
        for n,delta,votes,which,times,h in self.rank(q,240) or []:
            support=times[which]
            evidence=set(zip(support,h[which]))
            if support.max()<49 or np.ptp(support)<8 or len(set(h[which]))<8:continue
            if len(evidence-used)<8:continue
            anchor=t-2.35-delta
            self.pending[n]=anchor
            if votes<19 and abs(prev.get(n,-1000)-anchor)>.16:continue
            group,lines=self.info(n)
            if not lines:continue
            used.update(evidence)
            old=self.groups.get(group)
            if old and old['seen']==t:continue
            if old and old['id']==n and abs(old['start']-anchor)<.2:anchor=old['start']
            self.groups[group]=dict(group=group,id=n,lines=lines,start=anchor,seen=t,votes=votes)
        result=[]
        for group,item in list(self.groups.items()):
            age=t-item['seen']
            if age>=8:
                del self.groups[group];continue
            pos=t-item['start']
            cue=next((l for l in reversed(item['lines']) if l[0]<=pos<=l[1]+.85),None)
            if not cue and pos<item['lines'][0][0]:continue
            latest=cue or next((l for l in reversed(item['lines']) if l[0]<=pos),item['lines'][0])
            result.append(dict(group=group,id=item['id'],age=age,visible=bool(cue and age<2.5),
                               zh=latest[2],en=latest[3],votes=item['votes']))
        return result
