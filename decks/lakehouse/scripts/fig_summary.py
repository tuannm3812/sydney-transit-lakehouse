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
d.text((x0+n*(bw+gap)-gap+12,base-40),'90%',font=f(38),fill=BODY); d.text((x0+n*(bw+gap)-gap+12,top-34),'100%',font=f(38),fill=BODY)
im.save(A+'project/sum-capture.png')

# 2. Outcomes: 1,000 checked trips as dots (R4-01: 98.9% ran, 1.0% cancelled, 0.08% ghosts)
im,d=canvas(); cols,rows_=50,20; sx=W/cols; sy=15.5; r=5
late={(7,3),(13,12),(19,6),(24,16),(28,2),(33,10),(38,5),(41,14),(45,8),(11,18)}; ghost=(22,9)
for i in range(cols):
    for j in range(rows_):
        x=(i+.5)*sx; y=8+(j+.5)*sy
        if (i,j)==ghost: continue
        q=(i,j) in late; c='#E8A33D' if q else '#A9C6C2'; k=9 if q else r
        d.ellipse([x-k,y-k,x+k,y+k],fill=c)
gx=(ghost[0]+.5)*sx; gy=8+(ghost[1]+.5)*sy
d.ellipse([gx-16,gy-16,gx+16,gy+16],fill='white'); d.ellipse([gx-12,gy-12,gx+12,gy+12],fill='#440154')
x=0
for c,t in [('#A9C6C2','989 ran'),('#E8A33D','10 cancelled'),('#440154','1 ghost')]:
    d.ellipse([x,355,x+32,387],fill=c); d.text((x+44,340),t,font=f(48,True),fill=INK); x+=44+d.textlength(t,font=f(48,True))+44
im.save(A+'project/sum-outcomes.png')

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

# 4. Bunching by hour, weekdays (R4-01): the afternoon stands out
im,d=canvas(); hrs=[0.81,2.78,3.88,3.32,2.19,1.91,2.15,2.42,2.50,4.11,4.94,4.94,4.84,2.92,1.64]
bw=W/len(hrs); base=335; top=64
for i,v in enumerate(hrs):
    h=(base-top)*v/4.94; x=i*bw; d.rounded_rectangle([x+6,base-h,x+bw-6,base],radius=6,fill='#440154' if i in (10,11) else '#8FA3C4')
d.text((bw*2.5,base-(base-top)*3.88/4.94-52),'3.9%',font=f(42,True),fill=INK,anchor='ma')
d.text((bw*11,4),'4.9%',font=f(46,True),fill='#440154',anchor='ma')
for i,t in [(0.5,'6 am'),(6.5,'noon'),(11,'4 to 5 pm'),]: d.text((i*bw if i>1 else 0,base+14),t,font=f(40),fill=BODY,anchor='ma' if i>1 else None)
im.save(A+'project/sum-bunching.png')

# Agenda strip: one route across the five chapters, with vehicles and poll ticks
SW,SH=3502,288; im=Image.new('RGBA',(SW,SH),(0,0,0,0)); d=ImageDraw.Draw(im)
seg=(SW-40)/5; ly=190
for i,k in enumerate(['slate','blue','teal','plum','ochre']):
    x0=20+i*seg; d.line([(x0,ly),(x0+seg,ly)],fill=C[k],width=14)
    for s in range(3):
        cx=x0+seg*(0.18+0.32*s); d.ellipse([cx-20,ly-20,cx+20,ly+20],fill='white',outline=C[k],width=10)
    for t in range(14):
        tx=x0+18+t*seg/14; filled=(t%2==0) or k=='blue'
        d.rounded_rectangle([tx,40,tx+22,92],radius=5,fill=C[k] if filled else None,outline=C[k],width=4)
    vx=x0+seg*0.48; d.rounded_rectangle([vx,ly-34,vx+110,ly+34],radius=14,fill=C[k])
    for w in range(3): d.rectangle([vx+12+w*32,ly-20,vx+34+w*32,ly+2],fill='white')
im.save(A+'project/agenda-strip.png')
