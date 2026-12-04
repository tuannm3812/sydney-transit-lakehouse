"""Gold dry run (R2-01): four measured checks as tiles, and on-time share at last stops against other stops.
Source: repo branch claude/project-thread-f85f65 at 4e6c668, docs/reports/marts-dryrun-20261121.md (PR 22)."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; TEAL='#2E6B66'; RED='#B23A2E'; SOFT='#F4F5F6'; GOLD='#A27C10'; DGOLD='#6E520A'
V=['#3B528B','#21918C','#5EC962']
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
W,H=1806,1000; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
# key row
kx=0
for c,t in [(TEAL,'Passes its bar'),(RED,'Bar the check must clear'),(V[0],'Last stop'),(V[1],'Other stops')]:
    if t.startswith('Bar'): d.line([(kx+8,2),(kx+8,32)],fill=c,width=5); kx+=24
    else: d.rounded_rectangle([kx,6,kx+40,30],radius=6,fill=c); kx+=52
    d.text((kx,2),t,font=f(26),fill=BODY); kx+=d.textlength(t,font=f(26))+40
TOP=56; G=22; CW=(W-G)/2; CH=300
def tile(x,y,ic,title,big,sub):
    d.rounded_rectangle([x,y,x+CW,y+CH],radius=14,outline=HAIR,width=3)
    d.rounded_rectangle([x+24,y+24,x+80,y+80],radius=12,fill=GOLD); paste(im,ic,'white',40,x+32,y+32)
    d.text((x+98,y+30),title,font=f(32,True),fill=INK)
    d.text((x+28,y+100),big,font=f(76,True),fill=TEAL)
    d.text((x+28+d.textlength(big,font=f(76,True))+18,y+136),sub,font=f(28),fill=BODY)
    return x+28,y+200
# tile 1: dbt nodes
x,y=tile(0,TOP,'check_circle','dbt models and tests','33 of 33','pass: 1 seed, 13 models, 19 tests')
for k in range(33):
    bx=x+k*((CW-56)/33); d.rounded_rectangle([bx,y+10,bx+(CW-56)/33-6,y+56],radius=4,fill=TEAL)
# tile 2: timetable match
x,y=tile(CW+G,TOP,'account_tree','Realtime trips that match the timetable','99.7%','of 9,639 bus trips, 18 Nov')
x1=CW+G+CW-28; lo,hi=90,100; sc=lambda v:x+(v-lo)/(hi-lo)*(x1-x)
d.rectangle([x,y+14,x1,y+52],fill=SOFT); d.rectangle([x,y+14,sc(99.71),y+52],fill=TEAL)
d.line([(sc(95),y),(sc(95),y+66)],fill=RED,width=5); d.text((sc(95)+8,y+58),'bar 95%',font=f(24,True),fill=RED)
d.text((x,y+58),'90%',font=f(22),fill=BODY); d.text((x1,y+58),'100%',font=f(22),fill=BODY,anchor='ra')
# tile 3: distance
y0=TOP+CH+G; x,y=tile(0,y0,'location_on','Bus to stop at the observed arrival','48 m','median, 132,153 arrivals')
x1=CW-28; mx=600; sc=lambda v:x+v/mx*(x1-x)
for j,(lab,v,c) in enumerate([('observed arrival',48,TEAL),('timetabled time',568,BODY)]):
    yy=y-4+j*44; d.rectangle([x,yy+6,sc(v),yy+28],fill=c); d.text((sc(v)+10,yy+2),f'{v} m, {lab}',font=f(24,True),fill=c) if v<300 else d.text((x+10,yy+2),f'{lab}: {v} m',font=f(24,True),fill='white')
# tile 4: trip left the feed
x,y=tile(CW+G,y0,'directions_bus','Trips that left the feed (D-036)','4,716','last-stop arrivals from 5,380 rows')
tot=5380; parts=[(4716,TEAL,'last stop reached'),(5380-4716,'#B8C4C2','no arrival added')]; xx=x; x1=CW+G+CW-28
for n,c,l in parts:
    w=(x1-x)*n/tot; d.rectangle([xx,y+14,xx+w,y+52],fill=c); xx+=w
d.text((x,y+60),'4,716 last stop reached',font=f(24,True),fill=TEAL); d.text((x1,y+60),'664 added none',font=f(24),fill=BODY,anchor='ra')
# bottom: on-time share
y0=TOP+2*(CH+G); d.rounded_rectangle([0,y0,W-2,H-4],radius=14,fill=SOFT)
d.text((28,y0+18),'On time at the stop',font=f(32,True),fill=INK); d.text((28+d.textlength('On time at the stop',font=f(32,True))+16,y0+22),'1 min early to 5 min late',font=f(26),fill=BODY)
bx0=270; bx1=W-170; bh=58
for j,(lab,v,c) in enumerate([('Last stop',49.4,V[0]),('Other stops',66.4,V[1])]):
    yy=y0+82+j*(bh+18); d.text((bx0-24,yy+12),lab,font=f(30,True),fill=INK,anchor='ra')
    d.rectangle([bx0,yy,bx1,yy+bh],fill='white'); d.rectangle([bx0,yy,bx0+(bx1-bx0)*v/100,yy+bh],fill=c)
    d.text((bx0+(bx1-bx0)*v/100+14,yy+10),f'{v}%',font=f(34,True),fill=c)
d.text((bx1,y0+22),'100%',font=f(24),fill=BODY,anchor='ra')
d.text((28,H-50),'Likely cause, per the report: timetables hold recovery time at the end of the line.',font=f(26),fill=BODY)
im.save(A+'project/gold-dryrun.png'); print(W,H,y0)
