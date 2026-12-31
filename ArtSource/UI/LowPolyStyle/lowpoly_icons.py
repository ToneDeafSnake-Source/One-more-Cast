import numpy as np, math
from PIL import Image, ImageDraw, ImageFont
N=1600; OUT=512

def rot(yaw,pitch,roll=0):
    a,b,c=map(math.radians,(yaw,pitch,roll))
    Ry=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]])
    Rx=np.array([[1,0,0],[0,math.cos(b),-math.sin(b)],[0,math.sin(b),math.cos(b)]])
    Rz=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]])
    return Rx@Ry@Rz

def slab(pts,z0,z1,col,bev=0.05,dome=0.0):
    """extruded, chamfered shape; pts counter-clockwise"""
    P=np.array(pts,float); n=len(P); c=P.mean(0); inset=[]
    for i in range(n):
        a,b,d=P[i-1],P[i],P[(i+1)%n]
        def nin(u,v):
            e=v-u; m=np.array([-e[1],e[0]]); return m/np.linalg.norm(m)
        n1,n2=nin(a,b),nin(b,d); m=n1+n2; m/=np.linalg.norm(m)
        inset.append(b+m*bev/max(0.35,m.dot(n1)))
    I=np.array(inset); T=[]
    f=[(x,y,z1) for x,y in I]; s=[(x,y,z1-bev) for x,y in P]; bk=[(x,y,z0) for x,y in P]
    ctr=(c[0],c[1],z1+dome)
    for i in range(n):
        j=(i+1)%n
        T+=[(f[i],f[j],ctr),(s[i],s[j],f[j]),(s[i],f[j],f[i]),(bk[i],bk[j],s[j]),(bk[i],s[j],s[i])]
    return [(t,col) for t in T]

def tube(path,r,col,sides=6):
    P=np.array(path,float); rings=[]
    for i,p in enumerate(P):
        d=P[min(i+1,len(P)-1)]-P[max(i-1,0)]; d/=np.linalg.norm(d)
        u=np.cross(d,[0,0,1]); 
        if np.linalg.norm(u)<1e-3: u=np.cross(d,[1,0,0])
        u/=np.linalg.norm(u); v=np.cross(d,u)
        rings.append([p+r*(math.cos(2*math.pi*k/sides)*u+math.sin(2*math.pi*k/sides)*v) for k in range(sides)])
    T=[]
    for a,b in zip(rings,rings[1:]):
        for k in range(sides):
            l=(k+1)%sides; T+=[(a[k],a[l],b[l]),(a[k],b[l],b[k])]
    for ring,p in ((rings[0],P[0]),(rings[-1],P[-1])):
        for k in range(sides): T.append((ring[k],ring[(k+1)%sides],p))
    return [(t,col) for t in T]

def ngon(cx,cy,r,n,off=0):
    return [(cx+r*math.cos(off+2*math.pi*k/n),cy+r*math.sin(off+2*math.pi*k/n)) for k in range(n)]
def rrect(cx,cy,w,h,k):
    x0,x1,y0,y1=cx-w/2,cx+w/2,cy-h/2,cy+h/2
    return [(x0+k,y0),(x1-k,y0),(x1,y0+k),(x1,y1-k),(x1-k,y1),(x0+k,y1),(x0,y1-k),(x0,y0+k)]

def render(tris,R,fill=0.86):
    V=np.array([t for t,_ in tris],float)@R.T
    xy=V[...,:2].reshape(-1,2); lo,hi=xy.min(0),xy.max(0)
    sc=N*fill/max(hi-lo); mid=(lo+hi)/2
    col=np.zeros((N,N,3)); zb=np.full((N,N),-1e18)
    L=np.array([-0.45,0.65,0.6]); L/=np.linalg.norm(L)
    for tri,(_,c) in zip(V,tris):
        X=(tri[:,0]-mid[0])*sc+N/2; Y=N/2-(tri[:,1]-mid[1])*sc; Z=tri[:,2]
        nrm=np.cross(tri[1]-tri[0],tri[2]-tri[0]); ln=np.linalg.norm(nrm)
        if ln<1e-12: continue
        nrm/=ln
        if nrm[2]<0: nrm=-nrm
        lit=0.56+0.56*max(0,nrm.dot(L))
        shade=np.clip(np.array(c)*lit+max(0,lit-0.98)*120,0,255)
        x0,x1=max(int(X.min()),0),min(int(X.max())+2,N); y0,y1=max(int(Y.min()),0),min(int(Y.max())+2,N)
        if x0>=x1 or y0>=y1: continue
        gx,gy=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5)
        den=(Y[1]-Y[2])*(X[0]-X[2])+(X[2]-X[1])*(Y[0]-Y[2])
        if abs(den)<1e-9: continue
        a=((Y[1]-Y[2])*(gx-X[2])+(X[2]-X[1])*(gy-Y[2]))/den
        b=((Y[2]-Y[0])*(gx-X[2])+(X[0]-X[2])*(gy-Y[2]))/den
        g=1-a-b
        inside=(a>=-1e-6)&(b>=-1e-6)&(g>=-1e-6)
        z=a*Z[0]+b*Z[1]+g*Z[2]
        m=inside&(z>zb[y0:y1,x0:x1])
        zb[y0:y1,x0:x1][m]=z[m]; col[y0:y1,x0:x1][m]=shade
    alpha=(zb>-1e17)*255
    im=Image.fromarray(np.dstack([col,alpha]).astype(np.uint8),'RGBA')
    return im.convert('RGBa').resize((OUT,OUT),Image.LANCZOS).convert('RGBA')

GOLD=(245,190,50); GOLD2=(255,214,80); DGOLD=(214,150,36)
STEEL=(196,204,214); DARK=(66,60,72)
CAN=(176,116,66); CAN2=(150,96,54); FLAP=(196,136,80); LEATH=(108,70,46)
BLUE=(62,156,208); BLUE2=(96,184,226); WHITE=(236,238,240)

def uscale(cx,cy,r):
    """one scale: straight shoulders, round bottom"""
    p=[(-1,0.62)]+[(math.cos(math.radians(g)),math.sin(math.radians(g))) for g in range(180,361,30)]+[(1,0.62),(0.55,0.9),(-0.55,0.9)]
    return [(cx+x*r,cy+y*r) for x,y in p]

TEAL=(46,158,166); LTEAL=(92,194,196); DTEAL=(24,100,112)
def scales():
    """currency icon: all-teal overlapping fish scales (Scale Fish colors)"""
    T=[]; cx,cy,r=0,-0.1,0.62
    faces=[TEAL,TEAL,LTEAL,TEAL,TEAL,LTEAL]
    for i,(dx,dy,h) in enumerate(((-0.95,0.95,0.0),(0.95,0.95,0.0),(0,0.95,0.07),(-0.5,0.15,0.15),(0.5,0.15,0.22),(0,-0.65,0.31))):
        x,y,k=cx+dx*r,cy+dy*r,r*0.78
        T+=slab(uscale(x,y,k),h-0.05,h+0.04,DTEAL,0.025)
        T+=slab(uscale(x,y+0.035*r/0.5,k*0.84),h,h+0.11,faces[i],0.05,0.04)
    return T,rot(0,0)
def lock():
    path=[(-0.48,0.0,0),(-0.48,0.45,0),(-0.38,0.74,0),(-0.17,0.9,0),(0.17,0.9,0),(0.38,0.74,0),(0.48,0.45,0),(0.48,0.0,0)]
    T=tube(path,0.14,STEEL,7)
    T+=slab(rrect(0,-0.45,1.55,1.15,0.14),-0.28,0.28,GOLD,0.1,0.04)
    T+=slab(rrect(0,0.07,1.62,0.17,0.04),-0.31,0.31,GOLD2,0.04)
    T+=slab(ngon(0,-0.37,0.17,8,math.pi/8),0.28,0.36,DARK,0.03)
    T+=slab([(-0.09,-0.75),(0.09,-0.75),(0.06,-0.40),(-0.06,-0.40)],0.28,0.35,DARK,0.02)
    return T,rot(0,0)

def bag():
    T=tube([(-0.28,0.72,-0.1),(-0.2,0.98,-0.1),(0.2,0.98,-0.1),(0.28,0.72,-0.1)],0.07,LEATH)
    T+=slab(rrect(0,-0.06,1.45,1.6,0.38),-0.4,0.3,CAN,0.13,0.03)
    T+=slab([(-0.73,0.2),(-0.4,0.04),(0.4,0.04),(0.73,0.2),(0.73,0.48),(0.45,0.79),(-0.45,0.79),(-0.73,0.48)],0.1,0.46,FLAP,0.09,0.03)
    T+=slab(rrect(0,-0.5,0.92,0.56,0.12),0.2,0.48,FLAP,0.08,0.02)
    T+=slab(rrect(0,0.12,0.22,0.72,0.04),0.38,0.53,LEATH,0.035)
    T+=slab(rrect(0,-0.14,0.46,0.36,0.07),0.48,0.60,GOLD,0.045)
    T+=slab(rrect(0,-0.14,0.24,0.16,0.03),0.55,0.62,LEATH,0.012)
    T+=slab(rrect(0,-0.09,0.06,0.2,0.02),0.58,0.65,GOLD2,0.012)
    return T,rot(0,0)
def cooler():
    # body, seam and lid share one width so they sit flush
    body=[(-0.86,-0.82),(0.86,-0.82),(1.0,-0.68),(1.0,0.27),(-1.0,0.27),(-1.0,-0.68)]
    T=slab(body,-0.56,0.56,BLUE,0.05,0.02)
    T+=slab([(-1.0,0.25),(1.0,0.25),(1.0,0.33),(-1.0,0.33)],-0.55,0.55,BLUE2,0.02)
    lid=[(-1.0,0.32),(1.0,0.32),(1.0,0.52),(0.89,0.63),(-0.89,0.63),(-1.0,0.52)]
    T+=slab(lid,-0.56,0.57,WHITE,0.06)
    T+=tube([(-0.62,0.56,0),(-0.52,0.93,0),(0.52,0.93,0),(0.62,0.56,0)],0.095,DARK)
    T+=slab(rrect(0,0.24,0.3,0.36,0.06),0.52,0.70,WHITE,0.04)
    for x in (-0.7,0.7): T+=slab(rrect(x,-0.86,0.3,0.14,0.04),-0.4,0.45,DARK,0.03)
    return T,rot(0,0)

ICONS={'icon_scales':scales,'icon_lock':lock,'icon_bag':bag,'icon_cooler':cooler}
if __name__=='__main__':
    import os
    out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'Icons'); os.makedirs(out,exist_ok=True)
    for name,fn in ICONS.items(): render(*fn()).save(os.path.join(out,name+'.png'))

def export_ui(name,box,size=192):
    """fit a rendered icon into the same canvas box as the image it replaces"""
    import os
    here=os.path.dirname(os.path.abspath(__file__))
    im=Image.open(os.path.join(here,'Icons',name+'.png')); im=im.crop(im.getbbox())
    w,h=box[2]-box[0],box[3]-box[1]; s=min(w/im.width,h/im.height)
    im=im.convert('RGBa').resize((round(im.width*s),round(im.height*s)),Image.LANCZOS).convert('RGBA')
    out=Image.new('RGBA',(size,size),(0,0,0,0)); out.alpha_composite(im,(box[0]+(w-im.width)//2,box[1]+(h-im.height)//2))
    os.makedirs(os.path.join(here,'UI'),exist_ok=True); out.save(os.path.join(here,'UI',name+'.png'))
