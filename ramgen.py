from pathlib import Path
lines=[]
for letter,size in [('a',84),('b',80)]:
 b=Path('block'+letter+'.bin').read_bytes()[:size]
 if len(b)!=size:raise ValueError("Invalid runtime block")
 lines.append('extern void ram'+letter+'r_10FC00(void);')
 lines.append('static const unsigned char code'+letter+'[]={'+','.join(map(str,b))+'};')
Path('neogeorecomp/src/private_blocks.h').write_text('\n'.join(lines)+'\n')
