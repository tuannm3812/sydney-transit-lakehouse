"""Small card figures for the summary slide and the agenda illustration strip (palette A, transparent)."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'
C={'slate':'#526174','blue':'#32658A','plum':'#825578','ochre':'#896521','teal':'#2E6B66'}
W,H=900,414
def canvas(w=W,h=H): im=Image.new('RGBA',(w,h),(0,0,0,0)); return im,ImageDraw.Draw(im)
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)

# 1. Capture: lowest feed each day against the 99% gate (STATUS daily log)
im,d=canvas(); top,base=70,330; x0=40; RED_='#B23A2E'
days=[('D1',100.0),('D2',99.58),('D3',93.82),('D4',99.98),('D5',100.0),('D6',99.31),('D7',100.0),('D8',100.0),('D9',99.93),('D10',99.58)]
lo,hi=90.0,100.0; gap=20; n=len(days); bw=(W-x0-150-(n-1)*gap)//n
yv=lambda v: base-(base-top)*(v-lo)/(hi-lo)
for i,(lab,v) in enumerate(days):
    x=x0+i*(bw+gap); d.rounded_rectangle([x,yv(v),x+bw,base],radius=10,fill=RED_ if v<99 else C['blue'])
    d.text((x+bw/2,base+14),lab,font=f(40,True),fill=RED_ if v<99 else INK,anchor='ma')
gy=yv(99)
for x in range(x0-10,x0+n*(bw+gap)-gap+10,36): d.line([(x,gy),(x+20,gy)],fill=INK,width=6)
d.text((x0,0),'99% gate',font=f(56,True),fill=INK)
d.text((x0+n*(bw+gap)-gap+12,base-40),'90%',font=f(38),fill=BODY); d.text((x0+n*(bw+gap)-gap+12,top-6),'100%',font=f(38),fill=BODY)
im.save(A+'project/sum-capture.png')

# 2. Volume: raw vs gzipped, with the bus trip-update share
im,d=canvas(); L,R=0,880
d.text((L,10),'Raw 15.8 GB',font=f(56,True),fill=INK)
d.rounded_rectangle([L,76,R,150],radius=10,fill=C['ochre'])
g=L+(R-L)*4.94/15.76
d.text((L,190),'Gzipped 4.9 GB',font=f(56,True),fill=INK)
d.rounded_rectangle([L,256,g,330],radius=10,fill='#D9C9A3')
d.rounded_rectangle([L,256,L+(g-L)*0.68,330],radius=10,fill=C['ochre'])
d.text((g+20,262),'68% bus trip updates',font=f(56),fill=BODY)
im.save(A+'project/sum-volume.png')

# 3. Replay: raw to gold, rebuilt from raw
im,d=canvas(); names=['Raw','Bronze','Silver','Gold']; bw2,gp=180,60; y0,y1=60,180
for i,n in enumerate(names):
    x=i*(bw2+gp); d.rounded_rectangle([x,y0,x+bw2,y1],radius=14,fill=C['plum'] if i==0 else 'white',outline=C['plum'],width=6)
    tb=d.textbbox((0,0),n,font=f(42,True)); d.text((x+(bw2-(tb[2]-tb[0]))/2,y0+36),n,font=f(42,True),fill='white' if i==0 else C['plum'])
    if i: d.line([(x-gp+6,120),(x-8,120)],fill=C["plum"],width=6); d.polygon([(x-6,120),(x-24,108),(x-24,132)],fill=C['plum'])
# replay path: from under Raw, along the bottom, up into Gold
px0=bw2/2; px1=3*(bw2+gp)+bw2/2; yb=330
d.line([(px0,y1+4),(px0,yb)],fill=INK,width=6); d.line([(px0,yb),(px1,yb)],fill=INK,width=6); d.line([(px1,yb),(px1,y1+22)],fill=INK,width=6)
d.polygon([(px1,y1+6),(px1-16,y1+30),(px1+16,y1+30)],fill=INK)
tb=d.textbbox((0,0),'replay rebuilds every layer',font=f(44)); tw=tb[2]-tb[0]
d.rectangle([(px0+px1)/2-tw/2-14,yb-30,(px0+px1)/2+tw/2+14,yb+30],fill=(0,0,0,0))
d.text(((px0+px1)/2-tw/2,yb+16),'replay rebuilds every layer',font=f(44),fill=INK)
im.save(A+'project/sum-replay.png')

# 4. Products: a ghost bus and a bunched pair
im,d=canvas()
def bus(x,y,fill,dash=False):
    if dash:
        for k in range(x,x+260,40): d.line([(k,y),(min(k+22,x+260),y)],fill=C['teal'],width=6); d.line([(k,y+110),(min(k+22,x+260),y+110)],fill=C['teal'],width=6)
        for k in range(y,y+110,36): d.line([(x,k),(x,min(k+20,y+110))],fill=C['teal'],width=6); d.line([(x+260,k),(x+260,min(k+20,y+110))],fill=C['teal'],width=6)
    else:
        d.rounded_rectangle([x,y,x+260,y+110],radius=18,fill=fill)
        for k in range(3): d.rectangle([x+24+k*76,y+22,x+80+k*76,y+60],fill='white')
d.line([(0,250),(880,250)],fill='#B9C9C6',width=8)
bus(20,120,None,True); d.text((40,280),'ghost',font=f(56,True),fill=C['teal'])
bus(330,120,C["teal"]); bus(610,120,C["teal"])
d.text((470,280),'bunched',font=f(56,True),fill=C['teal'])
im.save(A+'project/sum-products.png')

# Agenda strip: one route across the five chapters, with vehicles and poll ticks
SW,SH=3502,288; im=Image.new('RGBA',(SW,SH),(0,0,0,0)); d=ImageDraw.Draw(im)
seg=(SW-40)/5; ly=190
for i,k in enumerate(['slate','blue','plum','ochre','teal']):
    x0=20+i*seg; d.line([(x0,ly),(x0+seg,ly)],fill=C[k],width=14)
    for s in range(3):
        cx=x0+seg*(0.18+0.32*s); d.ellipse([cx-20,ly-20,cx+20,ly+20],fill='white',outline=C[k],width=10)
    for t in range(14):
        tx=x0+18+t*seg/14; filled=(t%2==0) or k=='blue'
        d.rounded_rectangle([tx,40,tx+22,92],radius=5,fill=C[k] if filled else None,outline=C[k],width=4)
    vx=x0+seg*0.48; d.rounded_rectangle([vx,ly-34,vx+110,ly+34],radius=14,fill=C[k])
    for w in range(3): d.rectangle([vx+12+w*32,ly-20,vx+34+w*32,ly+2],fill='white')
im.save(A+'project/agenda-strip.png')
