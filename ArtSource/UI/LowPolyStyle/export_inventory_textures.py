"""Exports the approved inventory mockup (tilted) as separate UI textures at 2x, into ./Inventory."""
import sys
sys.argv=['x','A','clean','tilt']
s=open('inventory_mockup.py',encoding='utf8').read()
s=s.split("alpha=(zb>-1e17)*255")[0].replace("W,H,S2=1920,1080,2","W,H,S2=1920,1080,4")
def put(marker,code,after=True):
    global s
    assert s.count(marker)==1,marker
    s=s.replace(marker,marker+code if after else code+marker)
# the broken block behind the close button is static, so it belongs to the frame
a=s.index("chipped(1552,152,1644,244"); b=s.index("box(1566,166,1630,230,96,RED",a)
block=s[a:b].strip().rstrip(';'); s=s[:a]+s[b:]
put("box(330,205,1590,825,10,CREAM,6,6)","\nsnap('parchment',(330,205,1590,825))")
put("# divider\n",block+"\nsnap('frame',(277,150,1643,890))\n",after=False)
put("random.seed(9)","snap('divider',(943,244,977,790))\n",after=False)
put("box(722,126,1198,204,80,CREAM,6,15,0,8)\nXF=None","\nsnap('title',(684,94,1236,232))")
put("WEAR=sys.argv[2]","snap('close',(1563,163,1633,233))\n",after=False)
put("for x,y in BT: slot(x,y,64)","\nclear()")
put("box(1134,718,1418,760,34,CREAM,4,10,0,6)\nXF=None","\nsnap('catch_bonus',(1106,701,1446,777))")
put("box(824,908,1096,968,34,CREAM,4,10,0,6)","\nsnap('scales_card',(810,894,1110,982))")
head="""
def clear():
    col[:]=0; zb[:]=-1e18
def snap(name,rect):
    alpha=(zb>-1e17)*255
    im=Image.fromarray(np.dstack([col,alpha]).astype(np.uint8),'RGBA').convert('RGBa').resize((W*2,H*2),Image.LANCZOS).convert('RGBA')
    im.crop(tuple(v*2 for v in rect)).save('Inventory/'+name+'.png'); clear()
"""
put("def c(r):",head.lstrip('\n'),after=False)
s=s.split("def star(")[0]+"clear()\nslot(100,100,80); snap('slot',(100,100,180,180))\n"
exec(compile(s,'export','exec'),{'__name__':'export'})
from PIL import Image, ImageEnhance
n=Image.open('Inventory/close.png'); n.save('Inventory/close_normal.png')
for k,f in (('hover',1.14),('pressed',0.82)):
    r,g,b,a=n.split(); m=Image.merge('RGBA',(*ImageEnhance.Brightness(Image.merge('RGB',(r,g,b))).enhance(f).split(),a)); m.save('Inventory/close_%s.png'%k)
import os; os.remove('Inventory/close.png')
