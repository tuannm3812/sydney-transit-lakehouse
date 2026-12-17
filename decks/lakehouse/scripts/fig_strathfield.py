"""Case study: trains from Strathfield towards Central, night of Tue 15 Dec 2026, 10 pm to 1:30 am (Mike, 16 Dec).
Source: dashboard/pages/stories/strathfield-15-dec.md and docs/queries/WALKTHROUGH.md (PR 118, main 01f03d3): gold tables on the
collector after 15 Dec was rebuilt at b38d354; cause from TfNSW's own service alert (first seen 5:50 pm, last updated 11:37 pm).
Network share from the daily brief of 15 Dec (98.8% of checked trips ran)."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from colours import V, MODE
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'; FI=A+'fonts/GoogleSans-Italic.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; TEAL='#2E6B66'; SOFT='#F4F5F6'; RED='#B23A2E'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
W,H=1806,1000; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
RAN=V[2]; CAN=V[0]; NEV='#C9CFD6'
# key on top
kx=0
for kind,t in [('ran','Ran'),('can','Cancelled in the feed'),('nev','Never seen')]:
    cy=18
    if kind=='ran': d.ellipse([kx,cy-12,kx+24,cy+12],fill=RAN)
    elif kind=='can': d.ellipse([kx,cy-12,kx+24,cy+12],fill=CAN); d.line([(kx+7,cy-5),(kx+17,cy+5)],fill='white',width=3); d.line([(kx+17,cy-5),(kx+7,cy+5)],fill='white',width=3)
    else: d.ellipse([kx,cy-12,kx+24,cy+12],outline=BODY,width=3)
    kx+=34; d.text((kx,2),t,font=f(26),fill=BODY); kx+=d.textlength(t,font=f(26))+40
TOP=52; G=22; TW=(W-3*G)/4; TH=196
def tile(i,title,big,sub,col):
    x=i*(TW+G); d.rounded_rectangle([x,TOP,x+TW,TOP+TH],radius=14,outline=HAIR,width=3)
    d.text((x+24,TOP+22),title,font=f(27,True),fill=INK)
    d.text((x+24,TOP+64),big,font=f(70,True),fill=col)
    d.text((x+24,TOP+152),sub,font=f(24),fill=BODY)
tile(0,'Ran, all lines','55%','22 of 40 due to Central',RAN)
tile(1,'Ran, T1 and T9','0%','0 of 18: 15 cancelled, 3 unseen',CAN)
tile(2,'Ran, every other line','100%','22 of 22; only 3 with a measured time',RAN)
tile(3,'Ran, whole network','98.8%','the daily brief for 15 Dec',BODY)
# panel A: by line
y0=TOP+TH+G; PW=(W-G)*0.40; PH=H-4-y0
d.rounded_rectangle([0,y0,PW,y0+PH],radius=14,outline=HAIR,width=3)
d.text((26,y0+18),'Trains due to Central, by line',font=f(30,True),fill=INK)
rows=[('T2','plat 7',11,11,0,0),('T1','plat 4',9,0,9,0),('T9','plat 5',9,0,6,3),('T3','plat 7',5,5,0,0),('Blue Mtns','plat 1, 2',3,3,0,0),('Central Coast','plat 1',3,3,0,0)]
bx0=210; bx1=PW-150; yy=y0+84; bh=44; unit=(bx1-bx0)/11
for ln,pl,due,ran,can,nev in rows:
    d.text((26,yy-2),ln,font=f(27,True),fill=INK); d.text((26,yy+28),pl,font=f(20),fill=BODY)
    x=bx0
    for n,c in ((ran,RAN),(can,CAN),(nev,NEV)):
        if n: d.rounded_rectangle([x,yy,x+n*unit-4,yy+bh],radius=6,fill=c); x+=n*unit
    lab=f'{round(ran/due*100)}% ran'; d.text((x+10,yy+6),lab,font=f(24,True),fill=RAN if ran else CAN)
    yy+=bh+36
d.text((26,y0+PH-78),'Only T1 and T9, cut by the tree at Waitara, failed;',font=f(25,True),fill=INK)
d.text((26,y0+PH-44),'every train on the other four ran',font=f(25),fill=BODY)
# panel B: platform board, every train from 10:45 pm
x0=PW+G; d.rounded_rectangle([x0,y0,W-2,y0+PH],radius=14,outline=HAIR,width=3)
d.text((x0+26,y0+18),'Every train from 10:45 pm, by platform',font=f(30,True),fill=INK)
T=lambda h,m: (h*60+m)-(22*60+45)  # minutes after 10:45 pm
span=T(24,35); lx0=x0+190; lx1=W-46; X=lambda t: lx0+(lx1-lx0)*t/span
trains=[(22,46,'7','ran'),(22,49,'5','can'),(22,52,'7','ran'),(22,56,'4','can'),(23,4,'1, 2','ran'),(23,4,'5','can'),(23,7,'7','ran'),(23,11,'4','can'),(23,12,'1, 2','ran'),(23,16,'7','ran'),(23,19,'5','can'),(23,22,'7','ran'),(23,26,'4','can'),(23,34,'5','can'),(23,37,'7','ran'),(23,41,'4','can'),(23,46,'7','ran'),(23,49,'5','nev'),(23,52,'7','ran'),(23,56,'4','can'),(24,4,'5','can'),(24,7,'7','ran'),(24,11,'4','can'),(24,15,'1, 2','ran'),(24,16,'7','ran'),(24,29,'1, 2','ran')]
lanes=[('4','T1 North Shore'),('5','T9 Northern'),('7','T2 and T3'),('1, 2','Intercity')]
LY={}; ly=y0+112; lh=92
for p,name in lanes:
    LY[p]=ly; d.rounded_rectangle([x0+20,ly-30,W-22,ly+30],radius=10,fill=SOFT)
    d.text((x0+34,ly-26),'Platform '+p,font=f(23,True),fill=INK); d.text((x0+34,ly+2),name,font=f(19),fill=BODY)
    ly+=lh
for h,m,p,r in trains:
    cx=X(T(h,m)); cy=LY[p]; R=14
    if r=='ran': d.ellipse([cx-R,cy-R,cx+R,cy+R],fill=RAN)
    elif r=='can':
        d.ellipse([cx-R,cy-R,cx+R,cy+R],fill=CAN); d.line([(cx-6,cy-6),(cx+6,cy+6)],fill='white',width=3); d.line([(cx+6,cy-6),(cx-6,cy+6)],fill='white',width=3)
    else: d.ellipse([cx-R,cy-R,cx+R,cy+R],fill='white',outline=BODY,width=3)
ay=ly-30
for lab,h,m in [('11 pm',23,0),('11:30',23,30),('midnight',24,0),('12:30 am',24,30)]:
    xx=X(T(h,m)); d.line([(xx,ay),(xx,ay+10)],fill=HAIR,width=3); w=d.textlength(lab,font=f(21)); d.text((min(max(xx-w/2,lx0-30),lx1-w+30),ay+14),lab,font=f(21),fill=BODY)
# the alert, quoted
qy=ay+52; d.rounded_rectangle([x0+20,qy,W-22,qy+114],radius=10,fill='#F3EEF5')
d.rectangle([x0+20,qy,x0+28,qy+114],fill=CAN)
d.text((x0+44,qy+12),'TfNSW service alert, 5:50 to 11:37 pm',font=f(22,True),fill=CAN)
d.text((x0+44,qy+44),'"Now ending at Strathfield due to a tree blocking the track',font=ImageFont.truetype(FI,23),fill=INK)
d.text((x0+44,qy+74),'and damaging the overhead wiring at Waitara."',font=ImageFont.truetype(FI,23),fill=INK)
d.text((x0+20,y0+PH-60),'On platform 7, trains were timetabled at most 15 minutes apart.',font=f(24,True),fill=INK)
im.save(A+'project/strathfield.png'); print(W,H,qy,y0+PH)
