import json, numpy as np
from PIL import Image, ImageDraw
D='C:/Users/concr/OneDrive/Desktop/'
g=json.load(open(D+'SM_FH_Props_BrokenBoards_Type2_Color1.gltf'))
buf=open(D+g['buffers'][0]['uri'],'rb').read()
def acc(i,dt,n):
    a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]
    return np.frombuffer(buf,dt,a['count']*n,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
I=acc(0,np.uint16,1).ravel(); P=acc(1,np.float32,3).astype(float)
tris=I.reshape(-1,3)
# connected pieces by shared positions
key={}; vid=np.array([key.setdefault(tuple(np.round(p,4)),len(key)) for p in P])
par=list(range(len(key)))
def f(x):
    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
    return x
for t in tris:
    p0,p1,p2=vid[t]; par[f(p1)]=f(p0); par[f(p2)]=f(p0)
boards={}
for t in tris: boards.setdefault(f(vid[t[0]]),[]).append(P[t])
B=[np.array(v) for v in boards.values()]
# lay each board flat along x (y is up)
out=[]
for b in B:
    q=b.reshape(-1,3); xz=q[:,[0,2]]; mid=xz.mean(0)
    w,v=np.linalg.eigh(np.cov((xz-mid).T)); ax=v[:,-1]; R=np.array([ax,[-ax[1],ax[0]]])
    uv=(xz-mid)@R.T; lo=uv.min(0); uv-=lo; h=q[:,1]-q[:,1].min()
    out.append(np.column_stack([uv,h]).reshape(-1,3,3))
