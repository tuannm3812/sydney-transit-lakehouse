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
 ('Run gold every night','hub','Built 2 Dec',BLUE,'Reliability marts for buses, trains, metro, light rail, ferries',
  [('done','Phase 1 gate passed: 672 of 672 table-hours identical'),('done','Gold builds one service day at a time'),('done','Nightly build, then the gate check')]),
 ('Pass the Phase 2 gate','schedule','About 9 Dec',BLUE,'The data-quality page green 7 days straight',
  [('done','First marts pass on real bus hours'),('done','Gate check judges every mode, every day'),('todo','Seven green days in a row')]),
 ('Ghosts and bunching','directions_bus','About 13 Dec',GREY,'Ghost-bus tracker and bunching radar on the live tables',
  [('done','First real days: 0.45% of trips missing'),('done','40 trips hand-checked, 0 lost'),('todo','20 ghost flags checked on history')]),
 ('Benchmark, pick a host','stream','Before early March 2027',GREY,'Redpanda and Spark on demand; the host after the credits',
  [('done','Rehearsed on a real peak hour'),('todo','One day, about 3 Dec, on 8 to 16 GB'),('todo','AWS or Hetzner, before credits end')]),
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
        ax=x1+gap/2; ay=top+100; d.polygon([(ax-16,ay-26),(ax+18,ay),(ax-16,ay+26)],fill=BLUE if i==0 else GREY)
im.save(A+'project/next-steps.png'); print(W,H)
