import json,os,sys,subprocess
from concurrent.futures import ThreadPoolExecutor
def g(u,o): os.makedirs(os.path.dirname(o),exist_ok=True); subprocess.run(['curl','-s','-L','-m','60','-o',o,u])
def one(n):
    d=json.loads(subprocess.run(['curl','-s','-m','20',f'https://api.polyhaven.com/files/{n}'],capture_output=True).stdout); k=d['gltf']; r='2k' if '2k' in k else list(k)[0]; f=k[r]['gltf']; b=f'models/{n}'; g(f['url'],f'{b}/{n}.gltf'); [g(v['url'],f'{b}/{p}') for p,v in f.get('include',{}).items()]; return n,r,sum(os.path.getsize(os.path.join(a,c)) for a,_,z in os.walk(b) for c in z)//1024
for r in ThreadPoolExecutor(8).map(one,sys.argv[1:]): print(*r,'KB')
