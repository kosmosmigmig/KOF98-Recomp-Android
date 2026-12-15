d=open('disc.iso','rb').read()
i=20*2048
while i<28*2048:
 if not d[i]: i+=2048-i%2048;continue
 name=d[i+33:i+33+d[i+32]].decode()
 if name in ['KF98.Z80','KF98.PRG','IPL.TXT']:
  a=int.from_bytes(d[i+2:i+6],'little')*2048;b=int.from_bytes(d[i+10:i+14],'little')
  open(name,'wb').write(d[a:a+b])
 i+=d[i]
