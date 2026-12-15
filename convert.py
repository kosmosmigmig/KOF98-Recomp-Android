from disc import *
import subprocess,shutil
out=pathlib.Path('payload');out.mkdir(exist_ok=True)
z=open('KF98.Z80','rb').read()
with open('neogeorecomp/src/cdmap.h','w') as m:
 for i,typ in enumerate(z[0x3038:0x3118]):
  a,b=z[0x329e+i*2:0x32a0+i*2]
  if typ==6 and a in [4,5]:print('[%d]=%d,'%(i+32,int('%02x'%b)*(1 if a==4 else -1)),file=m)
o=0
for j,k in enumerate(t):
 if j:
  b=b''.join(frames(o+150,k-150))
  subprocess.run(['ffmpeg','-v','error','-y','-f','s16be','-ar','44100','-ac','2','-i','pipe:0','-ar','55555','-f','s16le',str(out/('cd%02d.pcm'%(j+1)))],input=b,check=True)
  print(j+1,flush=True)
 o+=(k+3)//4*4
