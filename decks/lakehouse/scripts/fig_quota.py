"""Quota budget: 8 feeds measured (24 h report, D-024) plus light rail and ferries enabled 18 Nov (D-025, from their schedule), against 60,000 calls a day."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from colours import FEED, MODE, mode_badge
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; RED='#B23A2E'
C={'slate':'#526174','blue':'#32658A','plum':'#825578','ochre':'#896521'}
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
W,H=1600,680; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
L,R=40,1560; MAX=62000; sx=lambda v: L+(R-L)*v/MAX
OFF=180
y0,y1=80+OFF,200+OFF
d.text((L,18+OFF),'Measured 27,342 a day (46%); with 12 feeds 41,764 (70%)',font=f(30,True),fill=INK)
x=sx(0); acc=0
for v,c,lab,num in [(17280,FEED['Positions'],'Positions','17,280'),(8640,FEED['Trip updates'],'Trip updates','8,640'),(1440,FEED['Alerts'],'Alerts','1,440')]:
    acc+=v; x2=sx(acc); d.rectangle([x,y0,x2,y1],fill=c)
    if v>5000:
        d.text((x+16,y0+18),lab,font=f(30,True),fill='white'); d.text((x+16,y0+62),num+' / day',font=f(28),fill='white')
    else:
        d.line([(x+(x2-x)/2,y1),(x+(x2-x)/2,y1+62)],fill=FEED['Alerts'],width=3)
        d.text((x-60,y1+66),lab+' '+num,font=f(24,True),fill=INK)
    x=x2
used=sx(27364); nx=sx(27364+14400)
d.rectangle([used,y0,nx,y1],fill='#E3ECEB'); d.rectangle([used,y0,nx,y1],outline=MODE['Metro'],width=3)
g=sx(48000)
for k in range(int(y0-30),int(y1+30),16): d.line([(g,k),(g,k+8)],fill=C['ochre'],width=3)
d.text((g-8-d.textlength('80% guard',font=f(24,True)),y1+4),'80% guard',font=f(24,True),fill=C['ochre'])
d.text((used+18,y0+18),'+ light rail, ferries',font=f(30,True),fill=INK); d.text((used+18,y0+62),'+14,400 → 70%',font=f(28),fill=INK)
q=sx(60000); a=sx(60480)
d.line([(q,y0-14),(q,y1+14)],fill=INK,width=6)
t='Daily quota 60,000'; w=d.textlength(t,font=f(32,True)); d.text((q-w+3,4+OFF),t,font=f(32,True),fill=INK)
d.rectangle([q+3,y0+30,a+8,y1-30],fill=RED)
t='All 7 modes: 60,480'; w=d.textlength(t,font=f(28,True)); d.text((a+8-w,y1+20),t,font=f(28,True),fill=RED)
d.line([(L,y1),(R,y1)],fill=HAIR,width=2)
# KPI tiles
for k,(big,small,c) in enumerate([('60,000','calls a day, Bronze quota',INK),('70%','scheduled, 12 feeds',C['blue']),('0','rate-limit hits since 17 Nov','#2E7D4F'),('1 a second','staggered requests',C['slate'])]):
    tx=L+k*385; d.rounded_rectangle([tx,0,tx+365,112],radius=12,fill='#F6F7F9'); d.rectangle([tx,12,tx+7,100],fill=c)
    d.text((tx+24,10),big,font=f(44,True),fill=c); d.text((tx+24,68),small,font=f(24),fill=BODY)
# mode icons: in use (full colour) and next (faded)
for k,(ic,lab) in enumerate([('directions_bus','Bus'),('train','Trains'),('subway','Metro')]):
    xx=L+k*150; mode_badge(im,lab,xx,y1+16,48)
    d.text((xx+58,y1+24),lab,font=f(26,True),fill=INK)
for k,(ic,lab) in enumerate([('tram','Light rail'),('directions_boat','Ferries')]):
    xx=used+10+k*175; mode_badge(im,lab,xx,y1+16,48)
    d.text((xx+58,y1+24),lab,font=f(26,True),fill=INK)
# per-second strip
YS=370+OFF
d.text((L,YS+6),'Per second',font=f(30,True),fill=INK)
for i in range(12):
    xx=L+220+i*62; d.rounded_rectangle([xx,YS,xx+42,YS+42],radius=8,fill=FEED['Positions'])
d.text((L+220,YS+60),'1 request a second: 0 rate-limit hits since 17 Nov',font=f(28),fill=BODY)
for i in range(4):
    xx=L+1060+i*56; d.rounded_rectangle([xx,YS,xx+42,YS+42],radius=8,fill=RED if i==3 else '#C9D3DC')
d.text((L+1060,YS+60),'4th request in 1 s → 429',font=f(28),fill=RED)
im.save(A+'project/quota-budget.png')
