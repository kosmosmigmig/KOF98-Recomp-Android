from pathlib import Path
import re
for p in Path("generated").glob("recomp_*.c"):
 s=p.read_text()
 t=re.sub(r'(L_090E34: [^\n]+\n    \{ NG_INSN\(10\); if \()CC_LS',r'\1bus_peek16(0x090E34u)==0x6f0a ? CC_LE : CC_LS',s)
 if s!=t:p.write_text(t)
