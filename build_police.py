"""Prepare the optional police add-on from the upstream 2026.12.7 ZIP."""
import hashlib, json, shutil, sqlite3, struct, zipfile, zlib
from pathlib import Path
import numpy as np
import zstandard as zs

base=Path('police-build')
out=base/'Police'
out.mkdir(exist_ok=True,parents=True)
def check(f,h):
 with f.open('rb') as a:
  if hashlib.file_digest(a,'sha256').hexdigest()!=h:
   raise ValueError(f'Checksum mismatch: {f}')

source_zip=Path('upstream-police.zip')
check(source_zip,'9b7c8893a8080e6ed0accdd86ebab10e4b767629dffe839b774e8fa066429721')
bundle=zipfile.ZipFile(source_zip)
recipe=json.loads(bundle.read('GameSub/.distribution/recipe.json'))
def extract(name,target,h):
 with bundle.open('GameSub/.distribution/police/unified.'+name) as src,target.open('wb') as dst:
  shutil.copyfileobj(src,dst,1024*1024)
 check(target,h)

def database(name):
 meta=recipe['sqlite']['police/unified.'+name]
 compressed=base/(name+'.zst')
 extract(name+'.zst',compressed,meta['blob']['sha256'])
 with compressed.open('rb') as src,(out/name).open('wb') as dst:
  zs.ZstdDecompressor().copy_stream(src,dst)
 check(out/name,meta['file']['sha256'])

from numba import njit
spec=recipe['postings']['police/unified.']
def setup():
 offsets=base/'p_by_track.npy'
 extract('track-postings.offsets.npy',offsets,spec['files']['track-postings.offsets.npy']['sha256'])
 pos=np.load(offsets)
 blob=base/'police.zlib'
 extract('track-postings.delta.zlib',blob,spec['blob']['sha256'])
 source=base/'p_original.npy'
 raw=np.lib.format.open_memmap(source,mode='w+',dtype='<u4',shape=(int(pos[-1]),))
 with blob.open('rb') as f:
  for i in range(0,len(pos)-1,256):
   end=min(i+256,len(pos)-1)
   lo,hi=int(pos[i]),int(pos[end])
   size=struct.unpack('<I',f.read(4))[0]
   dec=zlib.decompress(f.read(size))
   if hi==lo:continue
   delta=np.frombuffer(dec,np.uint8).reshape(4,-1).T.copy().view('<u4').ravel()
   starts=np.unique(pos[i:end].astype(np.int64)-lo)
   starts=starts[starts<hi-lo]
   run=np.cumsum(delta,dtype='<u4')
   raw[lo:hi]=run-np.repeat(np.r_[np.uint32(0),run[starts[1:]-1]],np.diff(np.r_[starts,len(run)]))
 raw.flush()
 check(source,spec['files']['track-postings.packed.npy']['sha256'])
 counts=np.zeros(1048576,dtype=np.uint32)
 count(raw,counts)
 off=np.zeros(len(counts)+1,dtype='<u8')
 np.cumsum(np.where(counts>1000,0,counts),dtype=np.uint64,out=off[1:])
 assert off[-1]==181680987
 np.save(out/'offsets.npy',off)
 check(out/'offsets.npy',spec['files']['postings.offsets.npy']['sha256'])
 packed=np.lib.format.open_memmap(out/'packed.npy',mode='w+',dtype='<u4',shape=(int(off[-1]),))
 invert(raw,pos,counts,off.copy(),packed)
 packed.flush()
 check(out/'packed.npy',spec['files']['postings.packed.npy']['sha256'])
 print('verified',len(packed))
@njit
def count(raw,c):
 for x in raw:c[x&1048575]+=1
@njit
def invert(raw,pos,counts,p,packed):
 for n in range(len(pos)-1):
  for j in range(pos[n],pos[n+1]):
   x=raw[j]
   h=x&1048575
   if counts[h]<=1000:
    packed[p[h]]=(n<<10)|(x>>20)
    p[h]+=1
if __name__=='__main__':
 setup()
 database('tracks.sqlite')
 database('subtitles.zh-Hans.sqlite')
 from dispatch import Dispatch
 probe=Dispatch(out.resolve())
 assert probe.lookup(1)['zh']
 with zipfile.ZipFile('Police.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
  for name in ('tracks.sqlite','subtitles.zh-Hans.sqlite','packed.npy','offsets.npy'):
   z.write(out/name,'Police/'+name)
