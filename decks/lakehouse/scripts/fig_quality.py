"""Quality SLA cards: each check shows its threshold against what was measured (bullet bars)."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; RED='#B23A2E'; SOFT='#F4F5F6'
TEAL='#21918C'; PLUM='#825578'; OCHRE='#896521'; SLATE='#526174'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
W,H=1806,1000; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
def dashed(b,c,w=3,dash=14,gap=10):
    x0,y0,x1,y1=b
    for x in range(int(x0),int(x1),dash+gap): d.line([(x,y0),(min(x+dash,x1),y0)],fill=c,width=w); d.line([(x,y1),(min(x+dash,x1),y1)],fill=c,width=w)
    for y in range(int(y0),int(y1),dash+gap): d.line([(x0,y),(x0,min(y+dash,y1))],fill=c,width=w); d.line([(x1,y),(x1,min(y+dash,y1))],fill=c,width=w)
# key row on top
kx=0; ky=8
d.rectangle([kx,ky+4,kx+40,ky+26],fill=TEAL); d.text((kx+50,ky),'Measured, meets the SLA',font=f(24),fill=BODY); kx+=50+d.textlength('Measured, meets the SLA',font=f(24))+36
d.rectangle([kx,ky+4,kx+40,ky+26],fill=RED); d.text((kx+50,ky),'Measured, misses it',font=f(24),fill=BODY); kx+=50+d.textlength('Measured, misses it',font=f(24))+36
d.rectangle([kx,ky+4,kx+40,ky+26],fill='#E3E7EB'); d.text((kx+50,ky),'Allowed by the SLA',font=f(24),fill=BODY); kx+=50+d.textlength('Allowed by the SLA',font=f(24))+36
d.line([(kx+6,ky-2),(kx+6,ky+32)],fill=RED,width=5); d.text((kx+20,ky),'SLA line',font=f(24),fill=BODY); kx+=20+d.textlength('SLA line',font=f(24))+36

CW,CH=888,452; GX=26; TOP=60
cards=[
 dict(t='Capture rate',ic='check_circle',sev=('Fails the check','fail'),sla='At least 99% of scheduled polls, per feed',
      kind='bar',lo=93,hi=100,lim=99,val=(93,93.82),lab='93.82%',bad=True,ticks=[93,94,95,96,97,98,99,100],unit='%',good='right',
      verdict='Failed on day 3 in a TfNSW outage; clock restarted',state='bad'),
 dict(t='Freshness, p95',ic='schedule',sev=('Fails the check','fail'),sla='Positions 60 s, trip updates 90 s, alerts 300 s',
      kind='bar',lo=0,hi=90,lim=60,val=(6,15),lab='6 to 15 s',ticks=[0,15,30,45,60,75,90],unit=' s',good='left',
      verdict='At least 4 times faster than the SLA, day 1',state='ok'),
 dict(t='Stuck feed',ic='sync',sev=('Warns only','warn'),sla='Same SHA-256 for over 5 minutes',
      kind='text',big='1',biglab='warning: light rail trips, 27 min',
      verdict='Warn only: a frozen upstream is TfNSW\'s, not ours',state='ok'),
 dict(t='Referential integrity',ic='account_tree',sev=('Fails the mart','fail'),sla='trip_id and stop_id match that day\'s timetable',
      kind='bar',lo=90,hi=100,lim=95,val=(90,99.71),lab='99.7%',ticks=[90,92,94,96,98,100],unit='%',good='right',
      verdict='Bus trips, two real hours; other modes next',state='ok'),
]
for i,c in enumerate(cards):
    x=(i%2)*(CW+GX); y=TOP+(i//2)*(CH+26); plan=c['state']=='plan'
    if plan: dashed([x,y,x+CW,y+CH],PLUM)
    else: d.rounded_rectangle([x,y,x+CW,y+CH],radius=14,outline=HAIR,width=3)
    col=PLUM if plan else RED if c['state']=='bad' else TEAL
    d.rounded_rectangle([x+26,y+26,x+86,y+86],radius=12,fill=col); paste(im,c['ic'],'white',44,x+34,y+34)
    d.text((x+106,y+22),c['t'],font=f(40,True),fill=INK)
    sl,sk=c['sev']; sw=d.textlength(sl,font=f(22,True))+56; sx=x+CW-26-sw
    d.rounded_rectangle([sx,y+30,sx+sw,y+70],radius=20,fill='white',outline=RED if sk=='fail' else OCHRE,width=2)
    paste(im,'cancel' if sk=='fail' else 'warning',RED if sk=='fail' else OCHRE,24,sx+12,y+38); d.text((sx+42,y+37),sl,font=f(22,True),fill=RED if sk=='fail' else OCHRE)
    d.text((x+106,y+72),'SLA: '+c['sla'],font=f(27),fill=BODY)
    bx0,bx1,by=x+40,x+CW-40,y+190
    if c['kind']=='bar':
        sc=lambda v:bx0+(v-c['lo'])/(c['hi']-c['lo'])*(bx1-bx0)
        ok0,ok1=(sc(c['lim']),bx1) if c['good']=='right' else (bx0,sc(c['lim']))
        d.rectangle([bx0,by,bx1,by+70],fill=SOFT); d.rectangle([ok0,by,ok1,by+70],fill='#E3E7EB')
        a,b=c['val']; xa,xb=sc(a),sc(b)
        if xb-xa<14: xa=xb-14
        d.rectangle([xa,by+14,xb,by+56],fill=RED if c.get('bad') else TEAL)
        lx=sc(c['lim']); d.line([(lx,by-18),(lx,by+88)],fill=RED,width=5)
        lt=f"SLA {c['lim']}{c['unit']}"; tw=d.textlength(lt,font=f(24,True)); d.text((lx-tw/2,by-52),lt,font=f(24,True),fill=RED)
        lb=c['lab']; tw=d.textlength(lb,font=f(34,True))
        if xb-xa>tw+40:
            ex_=xb-16
            if ex_-tw-6<lx<ex_+6: ex_=lx-18
            d.text((ex_-tw,by+14),lb,font=f(34,True),fill='white')
        else: d.text((xb+14,by+14),lb+(', lowest feed on day 3' if c.get('bad') else ''),font=f(34,True),fill=RED if c.get('bad') else TEAL)
        for t in c['ticks']:
            tx=sc(t); d.line([(tx,by+70),(tx,by+80)],fill=BODY,width=2)
            s_=f'{t}{c["unit"]}'; w=d.textlength(s_,font=f(22)); d.text((min(max(tx-w/2,bx0-14),bx1+14-w),by+86),s_,font=f(22),fill=BODY)
    elif c['kind']=='text':
        d.text((bx0,by-34),c['big'],font=f(120,True),fill=TEAL); d.text((bx0+90,by+40),c['biglab'],font=f(34,True),fill=TEAL)
        d.text((bx0+90,by-6),'logged overnight on 21 Nov (day 4)',font=f(26),fill=BODY)
    else:
        d.rectangle([bx0,by,bx1,by+70],fill=SOFT)
        for k in range(int(bx0),int(bx1),22): d.line([(k,by),(k+16,by+70)],fill='#E6DCE3',width=3)
        lx=bx0+(bx1-bx0)*0.75; d.line([(lx,by-18),(lx,by+88)],fill=RED,width=5)
        lt='Target above 95%'; tw=d.textlength(lt,font=f(24,True)); d.text((lx-tw/2,by-52),lt,font=f(24,True),fill=RED)
        d.text((bx0+20,by+16),'Not measured yet',font=f(30,True),fill=PLUM)
    # verdict strip
    vy=y+CH-110; d.line([(x+30,vy),(x+CW-30,vy)],fill=HAIR,width=2)
    paste(im,'calendar_month' if plan else 'cancel' if c['state']=='bad' else 'status-yes',col,40,x+36,vy+32)
    d.text((x+90,vy+32),c['verdict'],font=f(32,True),fill=col)
im.save(A+'project/quality-slas.png'); print(W,H)
