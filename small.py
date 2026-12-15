from zipfile import ZipFile,ZIP_DEFLATED
from pathlib import Path
with ZipFile('base.apk','a') as z:
 z.write('dex/classes.dex','classes.dex')
 for f in ['compact/libmain.so','compact/libSDL2.so']: z.write(f,'lib/arm64-v8a/'+Path(f).name,ZIP_DEFLATED,5)
 for f in Path('payload').iterdir():
  if f.suffix!='.pcm':z.write(f,'assets/'+f.name,ZIP_DEFLATED,3)
 for f in Path('compact').glob('*.ogg'):z.write(f,'assets/'+f.name)
