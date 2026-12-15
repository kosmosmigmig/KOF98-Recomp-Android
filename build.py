"""Build only in a new private directory. Run from an x64 VS developer prompt."""
from pathlib import Path
import argparse,hashlib,os,shutil,subprocess,sys,zipfile,json,urllib.request
root=Path(__file__).resolve().parent
ap=argparse.ArgumentParser()
ap.add_argument('inputs',type=Path,help='directory with kof98.zip and neogeo.zip')
ap.add_argument('--cd',type=Path,help='optional personal KOF98 Neo Geo CD CHD v5')
ap.add_argument('--work',type=Path,required=True,help='new short path, outside checkout')
args=ap.parse_args()
inputs=args.inputs.resolve()
work=args.work.resolve()
if work.is_relative_to(root) or work.exists():sys.exit('Use a NEW work folder outside the repo')
if args.cd:
 disc=args.cd.resolve()
 if not disc.is_file():sys.exit('CD image missing')
 os.environ['K98_DISC']=str(disc)
sdk=Path(os.environ['ANDROID_HOME'])
for name in ['cmake','cl','git','ninja','javac','java','keytool','jar']+(['ffmpeg'] if args.cd else []):
 if not shutil.which(name):sys.exit('Missing tool '+name)
for part in ['ndk/28.2.13676358','build-tools/35.0.0','platforms/android-36/android.jar']:
 if not (sdk/part).exists():sys.exit('Missing Android component '+part)
def run(*a,**kw):
 print('>',*a,flush=True)
 subprocess.run(list(map(str,a)),check=True,**kw)
def get(repo,ref,dest):
 run('git','init','-q',dest)
 run('git','-C',dest,'remote','add','origin','https://github.com/'+repo+'.git')
 run('git','-C',dest,'fetch','--depth=1','origin',ref)
 run('git','-C',dest,'-c','core.autocrlf=false','checkout','--detach','FETCH_HEAD')
def cm(src,out,*extra):
 run('cmake','-S',src,'-B',out,'-G','Ninja','-DCMAKE_BUILD_TYPE=Release',*extra)
def py(f):run(sys.executable,f+'.py')
checks=json.loads((root/'checks.json').read_text())
work.mkdir(parents=True)
os.chdir(work)
for name in ['rom','pack','payload','compact','generated','classes','dex','apk','rama','ramb']:
 Path(name).mkdir()
for archive,items in checks.items():
 with zipfile.ZipFile(inputs/(archive+'.zip')) as z:
  for name,expected in items.items():
   if z.getinfo(name).file_size>16777216:raise ValueError(name)
   data=z.read(name)
   if hashlib.sha256(data).hexdigest()!=expected:raise ValueError('Different dump: '+name)
   Path('pack',name).write_bytes(data)
   if name not in ['242-p1.p1','242-p2.sp2']:
    Path('rom',name.split('.')[0]+'.bin' if archive=='kof98' else name).write_bytes(data)
get('danilopaulinodasilva/kof98recomp','44f873a3cca3827a48fca30fa8091da746311af0','.')
run('git','-c','core.autocrlf=false','submodule','update','--init','--recursive','--depth','1')
get('omegakatana92/The-King-of-Fighters-98-Recomp','ad868c24bccb43e71808c9b50621bea4a001388c','mvs')
get('libsdl-org/SDL','5d249570393f7a37e037abf22cd6012a4cc56a71','SDL')
get('atheros/xbrzscale','a2d8dce723e8fab548bf8460b46eeebfc64abca6','xbr')
for folder,patch in [('.','game'),('neogeorecomp','runtime')]:
 run('git','-C',folder,'apply','--whitespace=nowarn',root/(patch+'.patch'))
for src,dst in {'AndroidManifest.xml': 'AndroidManifest.xml', 'Game.java': 'Game.java', 'Home.java': 'Home.java', 'CMakeLists.txt': 'android/CMakeLists.txt', 'filter.cpp': 'android/filter.cpp', 'convert.py': 'convert.py', 'disc.py': 'disc.py', 'encode.py': 'encode.py', 'iso.py': 'iso.py', 'left.txt': 'left.txt', 'leftcorner.txt': 'leftcorner.txt', 'cdmix.h': 'neogeorecomp/src/cdmix.h', 'overlay.h': 'neogeorecomp/src/overlay.h', 'rp.h': 'neogeorecomp/src/rp.h', 'session.h': 'neogeorecomp/src/session.h', 'package.py': 'package.py', 'ramgen.py': 'ramgen.py', 'regen.py': 'regen.py', 'mark.xml': 'res/drawable/mark.xml', 'right.txt': 'right.txt', 'rightcorner.txt': 'rightcorner.txt', 'roster.py': 'roster.py', 'small.py': 'small.py', 'vs.txt': 'vs.txt'}.items():
 target=work/dst
 target.parent.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(root/src,target)
vorbis=urllib.request.urlopen('https://raw.githubusercontent.com/nothings/stb/033efa1bcb750136ac98e997d53833b758e0089b/stb_vorbis.c',timeout=40).read()
if hashlib.sha256(vorbis).hexdigest()!='97a8febc738e6a29fafc8d8bc557c7f17ad3db7ba6544485f59395cc6008b764':raise ValueError('Unexpected stb revision')
Path('neogeorecomp/src/stb_vorbis.inc').write_bytes(vorbis)
run('cl','/nologo','/O2','mvs/tools/decrypt.c')
run('./decrypt.exe','--rom-path','pack','--out','rom')
for p in Path('rom').iterdir():
 if p.name not in ['242-c%d.c%d'%(i,i) for i in range(1,9)]+['242-v%d.v%d'%(i,i) for i in range(1,5)]+['242-m1.m1','242-s1.s1']:shutil.copyfile(p,Path('payload')/p.name)
for f in ['stone.png','stone-red.png']:shutil.copyfile('assets/'+f,'payload/'+f)
shutil.copyfile('mvs/tests/play.txt','payload/play.txt')
shutil.copyfile('vs.txt','payload/vs.txt')
notices=['LICENSE','neogeorecomp/LICENSE','mvs/LICENSE','mvs/LICENSE-STATUS.md','mvs/THIRD_PARTY_NOTICES.md','SDL/LICENSE.txt','neogeorecomp/ext/ymfm/LICENSE','neogeorecomp/ext/z80/LICENSE','neogeorecomp/ext/musashi/readme.txt','xbr/xbrz/License.txt']
Path('payload/NOTICES.txt').write_text('\n'.join(Path(n).read_text(encoding='utf8',errors='replace') for n in notices)+'\n'+'\n'.join(vorbis.decode('utf8',errors='replace').splitlines()[-43:]),encoding='utf8')
if args.cd:
 get('rtissera/libchdr','72db197125ab29f1ef3bec4066884ec0e10851c8','chdr')
 cm('chdr','lib','-DCHDR_WANT_TESTS=OFF')
 run('cmake','--build','lib')
 for f in ['disc','iso','convert','encode']:py(f)
 if len(list(Path('compact').glob('*.ogg')))!=39:raise ValueError('Expected 39 CD tracks')
else:
 Path('neogeorecomp/src/cdmap.h').write_text('0,\n')
 p=Path('Home.java')
 p.write_text(p.read_text(encoding='utf8').replace('{"MVS","Neo Geo CD"}','{"MVS"}').replace('int[] defaults={0,1,1,','int[] defaults={0,1,0,' ).replace(' String k="map"',' String k="map"').replace(' LinearLayout r=new LinearLayout(this);r.setGravity',' LinearLayout r=new LinearLayout(this);r.setGravity').replace('void settings(int n,Button b,int dir){','void settings(int n,Button b,int dir){if(n==2 || n==11 || n==12){opts[n]=0;b.setText(n==2?"Son MVS":"CD absent");b.setEnabled(false);return;}'),encoding='utf8')
cm('.','host')
run('cmake','--build','host','--target','kof98_recomp','m68krecomp','m68kmake')
Path('entries.txt').write_text('')
def generate():
 run('host/kof98_recomp.exe','--rom-path','rom','--out','generated','--files','96','--entries','entries.txt')
 py('regen')
generate()
cm('.','host')
run('cmake','--build','host','--target','profiler','-j','8')
os.environ['K98_PROFILE']='1'
for width,script in [(400,'vs.txt'),(400,'right.txt'),(400,'left.txt'),(320,'payload/play.txt'),(400,'payload/play.txt')]:
 run('host/profiler.exe','--headless','--rom-path','rom','--width',width,'--input',script,'--frames','12500','--dump-misses','entries.txt')
py('roster')
merged=set(Path('entries.txt').read_text().splitlines())
for n in range(0,38,2):merged.update(Path('m%d.txt'%n).read_text().splitlines())
Path('entries.txt').write_text('\n'.join(sorted(merged))+'\n')
generate()
for letter in 'ab':
 run('host/neogeorecomp_build/m68krecomp.exe','--raw','block'+letter+'.bin','--base','0x10fc00','--entry','0x10fc00','--prefix','ram'+letter,'--out','ram'+letter,'--files','1')
py('ramgen')
cm('android','arm','-DCMAKE_TOOLCHAIN_FILE='+str(sdk/'ndk/28.2.13676358/build/cmake/android.toolchain.cmake'),'-DANDROID_ABI=arm64-v8a','-DANDROID_PLATFORM=android-28')
py('package')
print('Personal APK only. Do not upload:',work/'apk'/'KOF98-RP6-1.2.apk')


