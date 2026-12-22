"""Program time = capture time + offset. All times in seconds."""
class Timeline:
    def __init__(self):
        self.track=None
        self.pending=None
        self.quiet=None
        self.last=None

    def update(self,t,hit=None,silent=False):
        # hit = (track, position at audio block end, track duration)
        if self.last is not None and not 0<t-self.last<.8:
            self.__init__()
        self.last=t
        if silent:
            hit=None
            if self.quiet is None:self.quiet=t
        else:self.quiet=None
        if self.track is not None:
            if (t-self.anchor>=16 or t+self.offset>=self.duration or
                    (silent and t-self.quiet>=1.5)):
                self.track=None
        pending=self.pending
        self.pending=None
        if hit and 0<=hit[1]<hit[2]:
            n,pos,duration=hit
            offset=pos-t
            if n==self.track and abs(offset-self.offset)<=.45:
                delta=max(-.08,min(.08,(offset-self.offset)*.5))
                self.offset+=delta
                self.anchor=t
                return '校准',n,t+self.offset
            if pending and n==pending[0] and abs(offset-pending[1])<.2:
                action='锁定' if self.track is None else ('跳转' if self.track==n else '切台')
                self.track,self.offset,self.duration,self.anchor=n,offset,duration,t
                return action,n,pos
            self.pending=(n,offset)
            return '待确认',None,None
        if self.track is not None:
            return '推算',self.track,t+self.offset
        return '搜索',None,None
