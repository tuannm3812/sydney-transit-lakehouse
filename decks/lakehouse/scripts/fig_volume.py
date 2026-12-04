"""Source: repo docs/reports/quota-24h.md (24 h, 17 to 18 Nov, D-024).
Daily volume to scale: raw vs gzipped, split into bus trip updates and everything else, plus the per-snapshot facts behind it."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from colours import MODE, NEUTRAL, mode_badge
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; OCHRE='#896521'; BLUE=MODE['Bus']; SLATE='#526174'; SOFT='#F4F5F6'; LB=NEUTRAL
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
W,H=1806,1000; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
# legend on top
lx=0
for c,t in [(BLUE,'Bus trip updates'),(LB,'All other feeds')]:
    d.rectangle([lx,8,lx+40,34],fill=c); d.text((lx+52,4),t,font=f(26),fill=BODY); lx+=52+d.textlength(t,font=f(26))+40
d.text((lx,4),'GB per day, to scale',font=f(26),fill=BODY)
X0=300; X1=W-140; sc=(X1-X0)/16
def bar(y,lab,sub,bus,tot,big):
    d.text((0,y+8),lab,font=f(36,True),fill=INK); d.text((0,y+56),sub,font=f(26),fill=BODY)
    d.rectangle([X0,y,X0+bus*sc,y+100],fill=BLUE); d.rectangle([X0+bus*sc,y,X0+tot*sc,y+100],fill=LB)
    d.text((X0+tot*sc+18,y+22),big,font=f(48,True),fill=INK)
    t=f'{bus:g}'; w=d.textlength(t,font=f(36,True))
    if bus*sc>w+30: d.text((X0+bus*sc-w-16,y+30),t,font=f(36,True),fill=INK)
bar(70,'Raw received','as TfNSW sends it',11.8,15.8,'15.8')
bar(250,'Gzipped on disk','what lands on EC2',3.4,4.9,'4.9')
# compression bracket
ax=920; d.line([(ax,176),(ax,235)],fill=OCHRE,width=4); d.polygon([(ax,250),(ax-11,232),(ax+11,232)],fill=OCHRE)
d.text((ax+22,186),'gzip saves about 3.2 times overall',font=f(32,True),fill=OCHRE)
d.line([(X0,380),(X1+90,380)],fill=HAIR,width=2)
# fact tiles
tiles=[('directions_bus','4.7 MB','median bus trip-updates snapshot, raw; p95 8.9 MB'),('schedule','2,881','bus snapshots in 24 h, one every 30 s'),('storage','68%','of the gzipped day is bus trip updates')]
TW=(W-2*30)/3
for k,(ic,big,txt) in enumerate(tiles):
    x=k*(TW+30); y=420
    d.rounded_rectangle([x,y,x+TW,y+300],radius=14,fill=SOFT)
    if ic=='directions_bus': mode_badge(im,'Bus',x+28,y+30,68)
    else: d.rounded_rectangle([x+28,y+30,x+96,y+98],radius=12,fill=BLUE); paste(im,ic,'white',48,x+38,y+40)
    d.text((x+28,y+116),big,font=f(80,True),fill=INK)
    words=txt.split(' '); l1=[];l2=[]
    for wd in words:
        (l1 if d.textlength(' '.join(l1+[wd]),font=f(30))<TW-56 and not l2 else l2).append(wd)
    d.text((x+28,y+216),' '.join(l1),font=f(30),fill=INK); d.text((x+28,y+254),' '.join(l2),font=f(30),fill=INK)
# arithmetic strip
y=760; d.rounded_rectangle([0,y,W-4,H-4],radius=14,outline=HAIR,width=3)
d.text((30,y+30),'Why bus trip updates dominate',font=f(34,True),fill=INK)
d.text((30,y+88),'4.1 MB on average  ×  2,881 snapshots  ≈  11.8 GB a day, raw, from one feed.',font=f(34),fill=INK)
d.text((30,y+146),'Every other feed together adds about 3.9 GB raw a day; 0.9 GB of that is the timetable.',font=f(30),fill=BODY)
im.save(A+'project/volume-day.png'); print(W,H)
