"""Next-step roadmap for the 'next' slide: four steps in order, each with what has to be true and what is already in hand.
Sources: STATUS.md (gate, about 28 Nov, D-033/D-037), docs/10_incidents.md I-19 (server rehearsal 411 MB of 700 MB),
docs/reports/marts-dryrun-20261121.md (R2-01), PR 30 / D-038 (gold review, 4 bugs), cost slide (credits to early March 2027)."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; SOFT='#F4F5F6'; BLUE='#32658A'; GREY='#6B7681'; TEAL='#2E6B66'; OCHRE='#896521'
def wrap(d,text,font,width):
    out=[]; line=''
    for w in text.split():
        t=(line+' '+w).strip()
        if d.textlength(t,font=font)<=width: line=t
        else: out.append(line); line=w
    return out+[line]
STEPS=[
 ('Ops before launch','engineering','11 to 19 Dec',BLUE,'Disk, peak latency and the live gate',
  [('done','Disk: 14 days of silver kept'),('done','Peak latency: at most 34.9 s'),('todo','Live gate: earliest pass 22 Dec')]),
 ('Ask the network','psychology','11 to 16 Dec',BLUE,'Claude answers in SQL over the public data',
  [('done','CLI analyst, read-only'),('done','30-question eval written'),('done','Eval: 18, 28, then 30 of 30')]),
 ('Launch','public','About 20 Dec',BLUE,'Dashboard, README, final report and portfolio card tell one story',
  [('done','Dashboard, README, R4-01 Final'),('todo','Decks, final edition'),('todo','Portfolio card on the site')]),
 ('Pick the long-term host','cloud','By mid-Jan 2027',GREY,'Credits run out late Jan to early March 2027',
  [('done','Bill read: USD 37.58, all credits'),('todo','Paid AWS or Hetzner')]),
]
W,H=2464,1000; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
# key, one row on top
kx=0; ky=6
for c,lab in ((BLUE,'Now and next'),(GREY,'Later')):
    d.rounded_rectangle([kx,ky+6,kx+40,ky+30],radius=6,fill=c); d.text((kx+52,ky),lab,font=f(30),fill=BODY); kx+=52+d.textlength(lab,font=f(30))+48
paste(im,'check_box',TEAL,34,kx,ky+2); d.text((kx+44,ky),'In hand',font=f(30),fill=BODY); kx+=44+d.textlength('In hand',font=f(30))+48
d.rounded_rectangle([kx+4,ky+8,kx+28,ky+32],radius=5,outline=BODY,width=3); d.text((kx+44,ky),'Still to do',font=f(30),fill=BODY)
n=len(STEPS); gap=56; cw=(W-gap*(n-1))/n; top=74; bot=H-4
for i,(t,ic,when,c,what,items) in enumerate(STEPS):
    x0=i*(cw+gap); x1=x0+cw
    d.rounded_rectangle([x0,top,x1,bot],radius=16,fill='white',outline=HAIR,width=3)
    d.rounded_rectangle([x0,top,x1,top+200],radius=16,fill=c); d.rectangle([x0,top+170,x1,top+200],fill=c)
    # number badge and icon
    d.ellipse([x0+26,top+24,x0+90,top+88],fill='white'); nb=str(i+1); d.text((x0+58,top+56),nb,font=f(38,True),fill=c,anchor='mm')
    paste(im,ic,'white',52,x1-80,top+30)
    for j,l in enumerate(wrap(d,t,f(42,True),cw-60)[:2]): d.text((x0+28,top+104+j*50),l,font=f(42,True),fill='white')
    # when chip
    y=top+226; fn=f(30,True); tw=d.textlength(when,font=fn)
    d.rounded_rectangle([x0+28,y,x0+28+tw+44,y+50],radius=25,fill=SOFT,outline=c,width=3); d.text((x0+50,y+8),when,font=fn,fill=c)
    y+=78
    for l in wrap(d,what,f(37),cw-56)[:3]: d.text((x0+28,y),l,font=f(37),fill=INK); y+=50
    y+=24; d.line([(x0+28,y),(x1-28,y)],fill=HAIR,width=3); y+=30
    for st,txt in items:
        if st=='done': paste(im,'check_box',TEAL,40,x0+22,y)
        else: d.rounded_rectangle([x0+30,y+8,x0+56,y+34],radius=6,outline=BODY,width=3)
        ls=wrap(d,txt,f(35),cw-100)
        for j,l in enumerate(ls[:2]): d.text((x0+76,y+j*46),l,font=f(35),fill=INK if st=='done' else BODY)
        y+=46*len(ls[:2])+44
    if i<n-1:
        ax=x1+gap/2; ay=top+100; d.polygon([(ax-16,ay-26),(ax+18,ay),(ax-16,ay+26)],fill=BLUE if i<2 else GREY)
im.save(A+'project/next-steps.png'); print(W,H)
