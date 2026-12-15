import ctypes as c,glob,os,struct,pathlib
f=os.environ['K98_DISC']
l=c.CDLL(os.path.abspath('lib/chdr.dll'));h=c.c_void_p()
assert l.chd_open(f.encode(),1,None,c.byref(h))==0
r=open(f,'rb');hd=r.read(124); p=int.from_bytes(hd[48:56],'big'); n=int.from_bytes(hd[56:60],'big'); t=[]
while p:
 r.seek(p);tag,size,p=struct.unpack('>4sIQ',r.read(16)); t.append(int(r.read(size&0xffffff).split()[3].split(b':')[1]))
buf=c.create_string_buffer(n)
def frames(start,count):
 last=-1
 for i in range(start,start+count):
  a,b=divmod(i*2448,n)
  if a!=last:assert l.chd_read(h,a,buf)==0;last=a
  yield buf[b:b+2352]
if __name__=='__main__':
 print(n,t)
 with open('disc.iso','wb') as o:
  for x in frames(0,t[0]):o.write(x[16:2064])
