import os,subprocess,sys
from pathlib import Path
sdk=Path(os.environ['ANDROID_HOME'])
bt=sdk/'build-tools/35.0.0'
jar=sdk/'platforms/android-36/android.jar'
strip=sdk/'ndk/28.2.13676358/toolchains/llvm/prebuilt/windows-x86_64/bin/llvm-strip.exe'
def run(*a):subprocess.run(list(map(str,a)),check=True)
run('cmake','--build','arm','--target','main','-j','12')
for f in ['arm/libmain.so','arm/sdl/libSDL2.so']:run(strip,'--strip-all',f,'-o','compact/'+Path(f).name)
run('javac','-encoding','UTF-8','-source','8','-target','8','-classpath',jar,'-d','classes',*Path('SDL/android-project/app/src/main/java').rglob('*.java'),'Game.java','Home.java')
run('jar','cf','code.jar','-C','classes','.')
run('java','-cp',bt/'lib/d8.jar','com.android.tools.r8.D8','--min-api','30','--lib',jar,'--output','dex','code.jar')
run(bt/'aapt2.exe','compile','--dir','res','-o','resources.zip')
run(bt/'aapt2.exe','link','-I',jar,'--manifest','AndroidManifest.xml','-o','base.apk','resources.zip')
if not Path('local.jks').exists():
 run('keytool','-genkeypair','-keystore','local.jks','-alias','rp','-keyalg','RSA','-keysize','2048','-validity','10000','-dname','CN=Personal debug build','-storepass','android','-keypass','android')
run(sys.executable,'small.py')
run(bt/'zipalign.exe','-f','-p','4','base.apk','aligned.apk')
sign=['java','-jar',bt/'lib/apksigner.jar']
apk='apk/KOF98-RP6-1.2.apk'
run(*sign,'sign','--ks','local.jks','--ks-pass','pass:android','--out',apk,'aligned.apk')
run(*sign,'verify',apk)
