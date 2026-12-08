import re,os,requests,concurrent.futures as cf
from remotezip import RemoteZip
t=requests.get('https://repos.env.go.jp/web/analysis/hydrotool',timeout=30).text
urls=sorted(set(re.findall(r'https://repos\.env\.go\.jp/web/dat/watertool2025/[0-9]+waterdata[^"]*\.zip',t)))
print(len(urls))
OUT='/home/claude/dl/repos/all'
def dec(n): return re.sub(r'#U([0-9a-fA-F]{4})',lambda m:chr(int(m.group(1),16)),n)
def get(u):
    tag=u.rsplit('/',1)[1][:-4]
    d=f'{OUT}/{tag}'; os.makedirs(d,exist_ok=True)
    try:
        with RemoteZip(u,timeout=120) as z:
            n=0
            for info in z.infolist():
                b=os.path.basename(dec(info.filename))
                if ('仮想発電所リンク' in b or 'シナリオ別導入可能量' in b) and b.endswith(('.shp','.shx','.dbf','.prj')):
                    open(f'{d}/{b}','wb').write(z.read(info)); n+=1
        return tag,n
    except Exception as e: return tag,str(e)[:100]
with cf.ThreadPoolExecutor(4) as ex:
    for r in ex.map(get,urls): print(r)
