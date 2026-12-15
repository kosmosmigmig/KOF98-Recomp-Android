import subprocess as sp,os,concurrent.futures as cf,pathlib
def run(i):
 env=dict(os.environ,FIGHTER=str(i),FIGHTER2=str(i+1),STAGE=str((i//2)%9))
 p=sp.run(['host/profiler.exe','--headless','--rom-path','rom','--width','400','--input','vs.txt','--frames','3640','--screenshot','3500:r%d.png'%i,'--dump-misses','m%d.txt'%i],env=env,capture_output=True,timeout=300,check=True)
 print(i,p.returncode,p.stderr.decode()[-245:],flush=True)
with cf.ThreadPoolExecutor(5) as pool:list(pool.map(run,range(0,38,2)))
