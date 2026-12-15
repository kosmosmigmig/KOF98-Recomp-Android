import sys,pathlib,subprocess

import soundfile as sf,numpy as np
from concurrent.futures import ThreadPoolExecutor
def one(f):
 a=np.fromfile(f,'<i2').reshape(-1,2).astype('float32')/32768
 n=int(f.stem[2:])
 loop=n in (5,6,7,10,12,40,*range(13,25),*range(26,39))
 if loop:
  w=1111
  energy=(a[:len(a)//w*w].reshape(-1,w*2)**2).mean(axis=1)
  active=np.where(energy>1e-5)[0]
  if len(active)>10:
   a=a[max(0,active[0]-1)*w:(active[-1]+2)*w]
   L=min(5555,len(a)//10); t=np.linspace(0,1,L)[:,None]
   a[-L:]=a[-L:]*(1-t)+a[:L]*t
   a=a[L:]
 b=subprocess.run(['ffmpeg','-loglevel','error','-ar','55555','-ac','2','-f','f32le','-i','pipe:0','-ar','48000','-f','f32le','pipe:1'],input=a.tobytes(),stdout=subprocess.PIPE,check=True)
 out='compact/'+f.stem+'.ogg'
 with sf.SoundFile(out,'w',48000,2,format='OGG',subtype='VORBIS',compression_level=.48) as o:
  data=np.frombuffer(b.stdout,'<f4').reshape(-1,2)
  for i in range(0,len(data),8192):o.write(data[i:i+8192])
 assert sf.info(out).frames>0
with ThreadPoolExecutor(1) as pool:list(pool.map(one,sorted(pathlib.Path('payload').glob('*.pcm'))))
