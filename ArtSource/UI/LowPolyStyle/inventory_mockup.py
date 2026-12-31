import sys, math, random; sys.path.insert(0,'G:/Unreal Projects/OneMoreCast 5.8/ArtSource/UI/LowPolyStyle')
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from lowpoly_icons import slab, ngon, rrect, tube
random.seed(4)
W,H,S2=1920,1080,2
col=np.zeros((H*S2,W*S2,3)); zb=np.full((H*S2,W*S2),-1e18)
L=np.array([-0.45,0.65,0.6]); L/=np.linalg.norm(L)
def c(r): return tuple(v/0.898 for v in r)   # flat faces come out as given
LEAN=sys.argv[3] if len(sys.argv)>3 else 'straight'
XF=None   # (kind, centre x, centre y, amount) in screen coords, set while a leaning card is drawn
def lean(x,y,xf):
    kind,cx,cy,a=xf
    if kind=='tilt':
        r=math.radians(a); dx,dy=x-cx,y-cy
        return cx+dx*math.cos(r)-dy*math.sin(r), cy+dx*math.sin(r)+dy*math.cos(r)
    return x+a*(cy-y), y
def card_xf(cx,cy,deg,shear):
    return None if LEAN=='straight' else ('tilt',cx,cy,deg) if LEAN=='tilt' else ('slant',cx,cy,shear)
def draw(tris):
    for t,cl in tris:
        v=np.array(t,float)
        if XF:
            for p in v:
                x,y=lean(p[0],H-p[1],XF); p[0],p[1]=x,H-y
        v=v; n=np.cross(v[1]-v[0],v[2]-v[0]); ln=np.linalg.norm(n)
        if ln<1e-9: continue
        n/=ln
        if n[2]<0: n=-n
        lit=0.56+0.56*max(0,n.dot(L))
        sh=np.clip(np.array(cl)*lit+max(0,lit-0.98)*120,0,255)
        X=v[:,0]*S2; Y=(H-v[:,1])*S2; Z=v[:,2]
        x0,x1=max(int(X.min()),0),min(int(X.max())+2,W*S2); y0,y1=max(int(Y.min()),0),min(int(Y.max())+2,H*S2)
        den=(Y[1]-Y[2])*(X[0]-X[2])+(X[2]-X[1])*(Y[0]-Y[2])
        if x0>=x1 or y0>=y1 or abs(den)<1e-9: continue
        gx,gy=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5)
        a=((Y[1]-Y[2])*(gx-X[2])+(X[2]-X[1])*(gy-Y[2]))/den
        b=((Y[2]-Y[0])*(gx-X[2])+(X[0]-X[2])*(gy-Y[2]))/den
        g=1-a-b; z=a*Z[0]+b*Z[1]+g*Z[2]
        m=(a>=-1e-6)&(b>=-1e-6)&(g>=-1e-6)&(z>zb[y0:y1,x0:x1])
        zb[y0:y1,x0:x1][m]=z[m]; col[y0:y1,x0:x1][m]=sh
# boxes given in screen coordinates (x0,y0 top-left)
def box(x0,y0,x1,y1,z,color,bev=6,cut=8,dome=0.0,depth=20):
    pts=rrect((x0+x1)/2,H-(y0+y1)/2,x1-x0,y1-y0,cut)
    draw(slab(pts,z-depth,z,c(color),bev,dome))
def poly(pts,z,color,bev=4,dome=0.0,depth=12):
    draw(slab([(x,H-y) for x,y in pts][::-1],z-depth,z,c(color),bev,dome))
WOOD=[(134,84,45),(142,91,49),(124,77,42)]; WOODHI=(142,91,49); WOODD=(52,32,22); DARK=(36,25,22)
CREAM=(224,200,157); CREAM2=(200,174,134); SLOT=(178,142,100); GOLD=(196,142,46); TEAL=(28,108,124); RED=(146,50,30)
ROPE=(226,216,198); ROPE2=(202,190,170); IRON=(62,52,52)

def area(P): return sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(P,P[1:]+P[:1]))/2
def ears(P):
    idx=list(range(len(P))); T=[]
    cr=lambda a,b,c_: (b[0]-a[0])*(c_[1]-a[1])-(b[1]-a[1])*(c_[0]-a[0])
    guard=0
    while len(idx)>3 and guard<500:
        guard+=1
        for k in range(len(idx)):
            i,j,l=idx[k-1],idx[k],idx[(k+1)%len(idx)]
            if cr(P[i],P[j],P[l])<=0: continue
            if any(cr(P[i],P[j],P[m])>0 and cr(P[j],P[l],P[m])>0 and cr(P[l],P[i],P[m])>0 for m in idx if m not in (i,j,l)): continue
            T.append((i,j,l)); idx.pop(k); break
    T.append(tuple(idx[:3])); return T
def board(pts,z,color,bev=7,depth=20):
    """flat-faced plank from any outline (screen coords), chamfered edge"""
    P=[(x,H-y) for x,y in pts]
    if area(P)<0: P=P[::-1]
    A=np.array(P,float); n=len(A); I=[]
    for i in range(n):
        def nin(u,v):
            e=v-u; m=np.array([-e[1],e[0]]); return m/(np.linalg.norm(m)+1e-9)
        n1,n2=nin(A[i-1],A[i]),nin(A[i],A[(i+1)%n]); m=n1+n2; m/=(np.linalg.norm(m)+1e-9)
        I.append(A[i]+m*bev/max(0.5,m.dot(n1)))
    I=[tuple(p) for p in I]; T=[]
    for i,j,k in ears(I): T.append(((*I[i],z),(*I[j],z),(*I[k],z)))
    for i in range(n):
        j=(i+1)%n
        a_,b_=(*A[i],z-bev),(*A[j],z-bev); c_,d_=(*I[j],z),(*I[i],z)
        T+=[(a_,b_,c_),(a_,c_,d_),((*A[i],z-depth),(*A[j],z-depth),b_),((*A[i],z-depth),b_,a_)]
    draw([(t,c(color)) for t in T])
def broken(x0,y0,x1,y1,z,color,horiz,end0='slant',end1='slant',bites=1,cracks=1):
    L_=(x1-x0) if horiz else (y1-y0); T_=(y1-y0) if horiz else (x1-x0)
    j=lambda a=2.5: random.uniform(-a,a)
    def end(kind,u,d):      # points from v=0 to v=T at position u, d=+1 points outward
        sl=random.uniform(8,18)*random.choice((-1,1))
        if kind=='point': return [(u-d*16,0+j()),(u+d*6,T_*random.uniform(.35,.65)),(u-d*14,T_+j())]
        if kind=='split': return [(u,0),(u+d*2,T_*.34),(u-d*30,T_*.5),(u-d*6,T_*.62),(u-d*10,T_)]
        return [(u+sl/2,0+j()),(u-sl/2,T_+j())]
    def edge(v,inward,us):
        out=[]
        for u in us: out+=[(u-11,v+j(1)),(u+2,v+inward*random.uniform(10,15)),(u+9,v+j(1))]
        return out
    us=sorted(random.uniform(L_*.2,L_*.8) for _ in range(bites))
    top=[u for i,u in enumerate(us) if i%2==0]; bot=[u for i,u in enumerate(us) if i%2==1]
    mid_t=[(L_*.5+j(20),j(3.5))] if not top else []
    mid_b=[(L_*.45+j(20),T_+j(3.5))] if not bot else []
    e0=end(end0,0,-1); e1=end(end1,L_,1)
    loc=[e0[0]]+edge(0,1,top)+mid_t+e1+(edge(T_,-1,bot)+mid_b)[::-1]+e0[::-1][:-1]
    loc_b=edge(T_,-1,bot)
    loc=[e0[0]]+sorted(edge(0,1,top)+mid_t)+e1+sorted(loc_b+mid_b,reverse=True)+e0[1:][::-1]
    M=(lambda u,v:(x0+u,y0+v)) if horiz else (lambda u,v:(x0+v,y0+u))
    board([M(u,v) for u,v in loc],z,color)
    for _ in range(cracks):   # small wedge-shaped splits, like the pier boards
        u=random.uniform(L_*.12,L_*.88); side=random.choice((0,1)); v=T_-8 if side else 8
        dv=-1 if side else 1; ln=random.uniform(26,44)*random.choice((-1,1))
        tri=[M(u,v),M(u+ln,v+dv*T_*.16),M(u+ln*0.15,v+dv*T_*.24)]
        dk=tuple(int(q*0.66) for q in color)
        pass   # no cracks on the faces (random draws kept so shapes stay the same)
def beaten(x0,y0,x1,y1,z,color,cut=14,depth=9,bites=(),bev=6,wob=3.0,seed=1):
    """chipped panel: uneven corners and edges, V-shaped bites. bites = (side, position 0-1)"""
    r=random.Random(seed); j=lambda: r.uniform(-wob,wob); k=lambda: cut*r.uniform(.6,1.5)
    def side(p,q,name,inx,iny):
        out=[]
        for t in sorted([b[1] for b in bites if b[0]==name]+([0.33+r.uniform(-.08,.08),0.68+r.uniform(-.08,.08)])):
            x=p[0]+(q[0]-p[0])*t; y=p[1]+(q[1]-p[1])*t
            L=math.hypot(q[0]-p[0],q[1]-p[1]); ux,uy=(q[0]-p[0])/L,(q[1]-p[1])/L
            if any(b==(name,t) for b in bites):
                d=depth*r.uniform(.8,1.25)
                out+=[(x-ux*11,y-uy*11),(x+ux*1+inx*d,y+uy*1+iny*d),(x+ux*8,y+uy*8)]
            else: out.append((x+inx*j(),y+iny*j()))
        return out
    c1,c2,c3,c4,c5,c6,c7,c8=(k() for _ in range(8))
    P=[(x0+c1,y0+j())]+side((x0+c1,y0),(x1-c2,y0),'t',0,1)+[(x1-c2,y0+j()),(x1+j(),y0+c3)]
    P+=side((x1,y0+c3),(x1,y1-c4),'r',-1,0)+[(x1+j(),y1-c4),(x1-c5,y1+j())]
    P+=side((x1-c5,y1),(x0+c6,y1),'b',0,-1)+[(x0+c6,y1+j()),(x0+j(),y1-c7)]
    P+=side((x0,y1-c7),(x0,y0+c8),'l',1,0)+[(x0+j(),y0+c8)]
    board(P,z,color,bev)
def span(x0,y0,x1,y1,z,horiz,cuts,kinds):
    ln=(x1-x0) if horiz else (y1-y0)
    pts=[0]+[ln*q for q in cuts]+[ln]
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        e0,e1,bt=kinds[i]; off=random.uniform(-4,4)
        ga,gb=a+(5 if i else 0),b-(5 if i<len(pts)-2 else 0)
        if horiz: broken(x0+ga,y0+off,x0+gb,y1+off,z+i,WOOD[i%3],True,e0,e1,bt,1)
        else: broken(x0+off,y0+ga,x1+off,y0+gb,z+i,WOOD[(i+1)%3],False,e0,e1,bt,1)
def stud(x,y,z,r=13):
    draw(slab(ngon(x,H-y,r,8,math.pi/8),z-6,z,c((88,84,96)),4,4))

# window 280..1640 x 156..876
box(330,205,1590,825,10,CREAM,6,6)
exec(open('gl.py').read())
def real(i,x0,y0,x1,y1,color,horiz,z=30,flip=False):
    q=out[i].reshape(-1,3); Lm,Wm,Hm=q.max(0)
    u=q[:,0]/Lm; v=q[:,1]/Wm; h=np.minimum(q[:,2]/Hm,0.72)/0.72    # flat top face
    if flip: u=1-u
    X,Y=(x0+u*(x1-x0), y0+v*(y1-y0)) if horiz else (x0+v*(x1-x0), y0+u*(y1-y0))
    V=np.column_stack([X,H-Y,z+h*9]).reshape(-1,3,3)
    draw([(t,c(color)) for t in V])
for i,(b,x0,x1,fl) in enumerate(((3,300,748,False),(0,758,1176,False),(2,1186,1622,True))):
    real(b,x0,160,x1,230,WOOD[i%3],True,30+i,fl)
for i,(b,x0,x1,fl) in enumerate(((2,300,790,False),(4,800,1166,False),(3,1176,1622,True))):
    real(b,x0,802,x1,872,WOOD[(i+1)%3],True,30+i,fl)
for i,(b,y0,y1,fl) in enumerate(((3,180,560,False),(0,570,852,True))):
    real(b,284,y0,354,y1,WOOD[(i+1)%3],False,28+i,fl)
for i,(b,y0,y1,fl) in enumerate(((1,180,440,True),(2,450,852,False))):
    real(b,1566,y0,1636,y1,WOOD[i%3],False,28+i,fl)
def chipped(x0,y0,x1,y1,z,color,cut=16,broke=None,notches=(),bev=5):
    """one piece of wood: straight edges, a snapped-off corner and a few wide, shallow V chips.
    broke={'tl':(along x, along y)}  notches=((side, position, width, depth),)"""
    broke=broke or {}
    cs={k:broke.get(k,(cut,cut)) for k in ('tl','tr','br','bl')}
    def nick(side,a,b,inx,iny):
        out=[]
        for sd,t,w,d in sorted(notches,key=lambda n:n[1]):
            if sd!=side: continue
            L=math.hypot(b[0]-a[0],b[1]-a[1]); ux,uy=(b[0]-a[0])/L,(b[1]-a[1])/L
            x,y=a[0]+ux*L*t,a[1]+uy*L*t
            out+=[(x-ux*w*.55,y-uy*w*.55),(x+ux*w*.1+inx*d,y+uy*w*.1+iny*d),(x+ux*w*.45,y+uy*w*.45)]
        return out
    tl,tr,br,bl=cs['tl'],cs['tr'],cs['br'],cs['bl']
    a,b=(x0+tl[0],y0),(x1-tr[0],y0); c_,d=(x1,y0+tr[1]),(x1,y1-br[1])
    e,f=(x1-br[0],y1),(x0+bl[0],y1); g,h=(x0,y1-bl[1]),(x0,y0+tl[1])
    P=[a]+nick('t',a,b,0,1)+[b,c_]+nick('r',c_,d,-1,0)+[d,e]+nick('b',e,f,0,-1)+[f,g]+nick('l',g,h,1,0)+[h]
    # a snapped corner gets one jag in the middle so it reads as a break
    for k,p,q,inx,iny in (('tl',h,a,1,1),('tr',b,c_,-1,1),('br',d,e,-1,-1),('bl',f,g,1,-1)):
        if k in broke:
            m=((p[0]+q[0])/2+inx*3.5,(p[1]+q[1])/2+iny*3.5); P.insert(P.index(p)+1,m)
    board(P,z,color,bev)
def corner(kind,x,y,sx,sy):
    if kind=='rope':      # dark post top with a rope coil, like the pier bollards
        box(x-46,y-46,x+46,y+46,60,(92,57,34),10,20)
        draw(slab(ngon(x,H-y,32,8,math.pi/8),62,78,c((80,52,34)),8,6))
        rope_ring(x,y,30,86,11)
    elif kind=='iron':    # flush iron strap corner with flat square rivets
        box(x-46,y-46,x+46,y+46,60,WOODHI,8,8)
        o=lambda dx,dy:(x+sx*dx,y+sy*dy)
        pts=[o(-50,-50),o(50,-50),o(50,-16),o(-16,-16),o(-16,50),o(-50,50)]
        area=sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(pts,pts[1:]+pts[:1]))
        if area<0: pts=pts[::-1]
        for z,part in ((73,[o(-50,-50),o(-18,-50),o(-18,50),o(-50,50)]),(75,[o(-50,-50),o(50,-50),o(50,-18),o(-50,-18)])):
            xs=[p[0] for p in part]; ys=[p[1] for p in part]
            box(min(xs),min(ys),max(xs),max(ys),z,IRON,5,5)
        for dx,dy in ((-34,-34),(30,-34),(-34,30)):
            px,py=o(dx,dy); box(px-6,py-6,px+6,py+6,82,(150,136,126),4,3,2,6)
    else:                 # carved wood block with an inlaid diamond
        br={(1,1):({'tl':(30,30)},(('t',.62,24,7),)),(1,-1):({'bl':(30,30)},(('l',.45,24,7),)),(-1,-1):({'br':(30,30)},(('b',.4,24,7),))}.get((sx,sy),(None,()))
        chipped(x-46,y-46,x+46,y+46,60,(92,57,34),16,br[0],br[1],6)
        box(x-32,y-32,x+32,y+32,68,WOODHI,6,8,0)
        poly([(x,y-20),(x+20,y),(x,y+20),(x-20,y)],78,TEAL,6,3)
for x,sx in ((322,1),(1598,-1)):
    for y,sy in ((198,1),(834,-1)):
        if not (x==1598 and y==198): corner('carved',x,y,sx,sy)   # close button replaces this one
# divider
DIV=sys.argv[1] if len(sys.argv)>1 else 'A'
def rope_line(x,y0,y1,th,z):
    draw(tube([(x,H-y0,z-3),(x,H-y1,z-3)],th*0.7,c((150,132,108)),8))
    for k in range(int((y1-y0)//13)):
        y=y0+13*k
        draw(tube([(x-th*0.8,H-y,z),(x,H-(y+9),z+5),(x+th*0.8,H-(y+19),z)],th*0.5,c(ROPE if k%2 else ROPE2),6))
if DIV=='A':
    import json; board(json.load(open('divider.json')),28,WOOD[0])
elif DIV=='B':    # two broken boards lapped past each other
    broken(938,250,964,560,26,WOOD[2],False,'point','split',1,1)
    broken(956,470,982,782,30,WOOD[0],False,'split','point',1,1)
elif DIV=='C':    # rope tied off on two wood pegs
    rope_line(960,262,754,11,30)
    for y in (256,772): box(936,y-16,984,y+16,44,(92,57,34),7,9)
elif DIV=='D':    # stack of short broken boards
    for i in range(9):
        y=252+i*60
        broken(934+random.uniform(-4,4),y,986+random.uniform(-4,4),y+40,28,WOOD[i%3],True,'slant','slant',0,0)
random.seed(9)
# title plaque
XF=card_xf(960,165,-2.0,0.16)
chipped(690,108,1230,222,70,(92,57,34),30,{'tl':(52,30)},(('t',.82,34,9),('b',.24,36,8),('r',.55,26,8)),7)
box(722,126,1198,204,80,CREAM,6,15,0,8)
XF=None
# close button
chipped(1552,152,1644,244,88,(92,57,34),16,{'tr':(30,30)},(('r',.55,24,7),),6); box(1566,166,1630,230,96,RED,6,15)
for s in (1,-1):
    cx,cy=1598,198
    pts=[(cx+dx*0.707-dy*0.707*s, cy+dx*0.707*s+dy*0.707) for dx,dy in ((-24,-7),(24,-7),(24,7),(-24,7))]
    poly(pts,100+s,(244,236,224),4)
WEAR=sys.argv[2] if len(sys.argv)>2 else 'clean'
def slot(x,y,s=80):
    k=s/80
    if WEAR=='clean':
        box(x,y,x+s,y+s,20,(92,57,34),6,12)
    else:   # worn rim: uneven corners and a few shallow nicks, nothing broken off
        chipped(x,y,x+s,y+s,20,(92,57,34),12*k,{'tl':(16*k,11*k),'br':(11*k,16*k)},
                (('t',.68,13*k,2.8*k),('l',.6,12*k,2.5*k),('r',.3,11*k,2.2*k),('b',.34,14*k,2.8*k)),4)
    box(x+7,y+7,x+s-7,y+s-7,22,SLOT,3,9,-0.0,6)
    if WEAR=='B':   # faint scratches near the corners
        for (u,v,du,dv) in ((13,20,11,-8),(16,25,7,-5),(57,66,12,-7)):
            p=(x+u*k,y+v*k); q=(x+(u+du)*k,y+(v+dv)*k)
            poly([p,(q[0],q[1]),(q[0]+1.6*k,q[1]+1.6*k),(p[0]+1*k,p[1]+2.4*k)],23,(152,118,82),0.5,0,3)
BP=[(1276-224+col_*92,344+r*86) for r in range(4) for col_ in range(5)]
CO=[(642-224+col_*92,387+r*86) for r in range(2) for col_ in range(5)]
for x,y in BP+CO: slot(x,y)
BT=[(642-108+i*78,718) for i in range(3)]
for x,y in BT: slot(x,y,64)
# catch bonus and scales cards
RIM=(92,57,34)
XF=card_xf(1276,739,2.0,0.16)
chipped(1122,708,1430,770,30,RIM,13,{'tl':(24,14)},(('b',.3,24,5),('r',.5,20,5)))
box(1134,718,1418,760,34,CREAM,4,10,0,6)
XF=None
chipped(810,896,1110,980,30,RIM,18,{'br':(30,18)},(('t',.8,28,6),('l',.52,24,6)))
box(824,908,1096,968,34,CREAM,4,10,0,6)
def star(x,y,r=13):
    pts=[(x+(r if i%2==0 else r*0.45)*math.sin(math.pi*i/5), y-(r if i%2==0 else r*0.45)*math.cos(math.pi*i/5)) for i in range(10)]
    draw(slab([(a,H-b) for a,b in pts][::-1],30,44,c(GOLD),3,4))
for i in (2,6): x,y=BP[i]; star(x+66,y+14)

alpha=(zb>-1e17)*255
art=Image.fromarray(np.dstack([col,alpha]).astype(np.uint8),'RGBA').convert('RGBa').resize((W,H),Image.LANCZOS).convert('RGBA')
img=Image.new('RGBA',(W,H),(34,38,44,255)); img.alpha_composite(art)
d=ImageDraw.Draw(img)
K='K:/Game Projects/One More Cast/'
font=lambda s: ImageFont.truetype(K+'Fonts/hvd_edding.otf',s)
INK=(48,28,20)
def text(x,y,t,s,fill=INK): d.text((x,y),t,font=font(s),fill=fill,anchor='mm')
def card_text(x,y,t,s,deg):
    if LEAN!='tilt': return text(x,y,t,s)
    layer=Image.new('RGBA',(W,H),(48,28,20,0))
    ImageDraw.Draw(layer).text((x,y),t,font=font(s),fill=INK+(255,),anchor='mm')
    img.alpha_composite(layer.rotate(-deg,resample=Image.BICUBIC,center=(x,y)))
def paste(path,cx,cy,w,h=None):
    im=Image.open(path).convert('RGBA'); im=im.crop(im.getbbox()); k=min(w/im.width,(h or w)/im.height)
    im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS)
    img.alpha_composite(im,(round(cx-im.width/2),round(cy-im.height/2)))
I='G:/Unreal Projects/OneMoreCast 5.8/ArtSource/UI/LowPolyStyle/UI/'
card_text(960,166,'Inventory',58,-2.0)
def title(cx,y,icon,t):
    w=d.textlength(t,font=font(42)); x=cx-(w+66)/2
    paste(I+icon+'.png',x+27,y,58); text(x+66+w/2,y,t,42)
title(642,300,'icon_cooler','Cooler Storage'); title(1276,300,'icon_bag','Backpack')
F=K+'Images/Fish/Day Fish/'
fish=['Pier 1/Catfish','Pier 1/DuctFish','Pier 2/JuneBeetle','Pier 1/SeaBear','Pier 2/Agar','Pier 2/Triangel','Pier 1/SmoothEmberScale','Pier 2/Izatagar','Pier 1/Catefish']
for i,n in enumerate(fish):
    x,y=BP[i]; paste(F+n+'.png',x+40,y+44,66,54)
for i,n in enumerate(['Pier 2/Yellowfin Tuna','Pier 2/JuneBeetle','Pier 1/Catfish','Pier 2/Agar']):
    x,y=CO[i]; paste(F+n+'.png',x+40,y+44,66,54)
for i in (2,6): x,y=BP[i]; 
text(642-160,750,'Bait:',36)
card_text(1276,739,'Current catch bonus: 5',27,2.0)
w=d.textlength('Scales: 1,250',font=font(36)); x=960-(w+62)/2
paste(I+'icon_scales.png',x+24,938,52); text(x+62+w/2,938,'Scales: 1,250',36)
img.convert('RGB').save('G:/Unreal Projects/OneMoreCast 5.8/ArtSource/UI/StyleMockups/mockup_inventory_'+(('final' if LEAN=='straight' else LEAN) if WEAR=='clean' else 'slots_'+WEAR)+'.png')
