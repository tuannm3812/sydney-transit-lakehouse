"""Audience map: four audience columns (question, what they get, the view), fed by one lakehouse strip; chips show how audiences feed each other."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys,os; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from PIL import Image, ImageDraw, ImageFont, ImageOps
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'
BLUE='#32658A'; PLUM='#825578'; OCHRE='#896521'; TEAL='#2E6B66'; GOLD='#A8822A'
LIGHT={BLUE:'#E6EEF5',PLUM:'#F2EAF0',OCHRE:'#F6F0E3',TEAL:'#E8F2F0'}
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
W,H=2200,1219; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
def wrap(t,font,w):
    out=[];cur=''
    for wd in t.split():
        tr=(cur+' '+wd).strip()
        if d.textlength(tr,font=font)<=w: cur=tr
        else: out.append(cur); cur=wd
    return out+[cur]
CW,G=530,26; CH=812; BAND=176
cards=[
 (OCHRE,'JOURNALISTS, COUNCILS','newspaper','stake-press','Is there evidence for more buses?','On-time record, each number traced to a snapshot','Late trips per route, per month','Public quality page'),
 (BLUE,'COMMUTERS','directions_bus','stake-rider','Will my bus actually come?','A reliability score per route and stop, by hour','On-time share, ghost trips','Reliability dashboard'),
 (PLUM,'PLANNERS, OPERATORS','engineering','stake-planner','Where does delay start?','Headways and bunching per corridor, every 15 s','Headway gaps, bunching','Ghost bus and bunching radar'),
 (TEAL,'HIRING MANAGERS','work','stake-hiring','Can this person ship a pipeline?','A running system with tested SLAs and a monthly cost','Capture rate, freshness, cost','Public repo and this deck')]
for i,(c,lab,ic,ph,q,gets,meas,view) in enumerate(cards):
    x=i*(CW+G); d.rounded_rectangle([x,0,x+CW,CH],radius=16,fill=LIGHT[c])
    pp=A+f'project/{ph}.jpg'
    band=Image.new('RGB',(CW,BAND),c)
    if os.path.exists(pp):
        band=ImageOps.fit(Image.open(pp).convert('RGB'),(CW,BAND),centering=(0.5,{'stake-rider':0.12,'stake-press':0.55,'stake-planner':0.45}.get(ph,0.5)))
        ov=Image.new('RGB',(CW,BAND),c); band=Image.blend(band,ov,0.45)
    mask=Image.new('L',(CW,BAND),0); ImageDraw.Draw(mask).rounded_rectangle([0,0,CW,BAND+20],radius=16,fill=255)
    im.paste(band,(x,0),mask)
    if not os.path.exists(pp): paste(im,ic,'white',112,x+CW-112-28,(BAND-112)/2)
    else:
        d.rounded_rectangle([x+CW-104,BAND-104,x+CW-24,BAND-24],radius=12,fill=c); paste(im,ic,'white',60,x+CW-94,BAND-94)
    d.text((x+28,26),lab,font=f(28,True),fill='white')
    d.rounded_rectangle([x+28,BAND-62,x+28+d.textlength('Asks',font=f(24,True))+30,BAND-24],radius=19,fill='white')
    d.text((x+43,BAND-58),'Asks',font=f(24,True),fill=c)
    y=BAND+18
    ql=wrap(q,f(42,True),CW-56); assert len(ql)<=2,q
    for l in ql: d.text((x+28,y),l,font=f(42,True),fill=INK); y+=54
    y=BAND+22+2*54+12; d.line([(x+28,y),(x+CW-28,y)],fill='#C9D0D6',width=2); y+=26
    for head,icn,txt,n in [('GETS FROM THE GOLD MARTS','database',gets,2),('MEASURES','query_stats',meas,1),('VIEW','dashboard',view,1)]:
        paste(im,icn,c,32,x+28,y+1); d.text((x+70,y+2),head,font=f(25,True),fill=c); y+=46
        ls=wrap(txt,f(34),CW-56); assert len(ls)==n,(txt,ls)
        for l in ls: d.text((x+28,y),l,font=f(34),fill=INK); y+=46
        y+=30
# lakehouse strip
SY=975
d.rounded_rectangle([0,SY,W,H-4],radius=18,fill=GOLD)
for k,(col,nm,sub) in enumerate([('#9A6334','B','raw'),('#7D8791','S','clean'),('#C9A44A','G','marts')]):
    cx=80+k*160; cy=SY+92
    d.ellipse([cx-50,cy-50,cx+50,cy+50],fill=col,outline='white',width=5); w=d.textlength(nm,font=f(44,True)); d.text((cx-w/2,cy-28),nm,font=f(44,True),fill='white')
    w=d.textlength(sub,font=f(24,True)); d.text((cx-w/2,cy+60),sub,font=f(24,True),fill='white')
    if k<2: d.polygon([(cx+60,cy-14),(cx+60,cy+14),(cx+92,cy)],fill='white')
d.text((520,SY+30),'One lakehouse, built once',font=f(50,True),fill='white')
d.text((520,SY+104),'Every poll since 17 Nov flows bronze to silver to gold; all four',font=f(36),fill='white')
d.text((520,SY+154),'views read the same marts, so one fixed rule updates them all.',font=f(36),fill='white')
# arrows from strip up to each card
for i in range(4):
    cx=i*(CW+G)+CW/2
    d.line([(cx,SY-6),(cx,CH+26)],fill=GOLD,width=6); d.polygon([(cx-16,CH+30),(cx+16,CH+30),(cx,CH+8)],fill=GOLD)
# cross-link chips between neighbouring cards
def chip(t,cx,cy,c):
    fnt=f(27,True); w=d.textlength(t,font=fnt)+70
    d.rounded_rectangle([cx-w/2,cy-26,cx+w/2,cy+26],radius=26,fill='white',outline=c,width=3)
    paste(im,'sync',c,32,cx-w/2+16,cy-16); d.text((cx-w/2+56,cy-17),t,font=fnt,fill=c)
for i,t in [(0,'complaints become evidence'),(1,'late bus = bunched corridor'),(2,'the radar is the portfolio')]:
    chip(t,(i+1)*(CW+G)-G/2,CH+72,BODY)
im.save(A+'project/audience-map.png'); print(W,H)
