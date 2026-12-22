from timeline import Timeline
c=Timeline()
# Prior confirmed points only, plus an inferred preceding candidate.
anchors=[4,7,7.5,8,8.5,23.5,25.5,26,26.5,27,27.5,28,28.5,29,29.5,30]
for i in range(5,61):
    t=i/2
    m=(1,t+(41 if t<23 else 40.9),100) if t in anchors+[3.5] else None
    state,n,pos=c.update(t,m)
    if t>=4:assert n==1 and abs(pos-t-41)<=.101
    if t==23.5:assert state=='校准' and abs(pos-64.45)<.001
assert abs(pos-70.9)<.001
assert c.update(30.5,(2,2,60))[1]==None
assert c.update(31,(2,2.5,60))[0]=='切台'
assert c.update(31.5,(2,50,60))[1]==None
assert c.update(32,(2,50.5,60))[0]=='跳转'
for t in [32.5,33,33.5,34]:state,n,pos=c.update(t,None,True)
assert n is None
c.update(35,(1,10,100))
assert c.update(35.5,(1,10.5,100))[0]=='锁定'
for i in range(1,33):state,n,pos=c.update(35.5+i/2)
assert n is None
c.update(52,(1,99,100))
assert c.update(52.5,(1,99.5,100))[1]==1
assert c.update(53)[1]==None
c.update(53.5,(3,20,100))
assert c.update(54,(3,20.5,100))[1]==3
assert c.update(56)[1]==None
print('PASS replay, drift, switch, seek, silence, expiry, end, discontinuity')
