"""MVP: four product cards with what each is, the skills it proves and its live status."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; TEAL='#2E6B66'; PALE='#E8F2F0'; SOFT='#F4F5F6'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
W,H=1806,1000; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
def wrap(t,font,w):
    out=[];cur=''
    for wd in t.split():
        tr=(cur+' '+wd).strip()
        if d.textlength(tr,font=font)<=w: cur=tr
        else: out.append(cur); cur=wd
    return out+[cur]
cards=[(1,'Ghost buses and timetable honesty','directions_bus','Scheduled trips that never appear or vanish mid-route, scored per route',['Stream-to-batch joins','Late data','Idempotent upserts'],'Phase 3','trip updates, positions, timetable'),
 (2,'Bunching radar','analytics','Two buses on one route closer than a headway threshold, as an event log and heatmap',['Stateful streaming','Windowing','Geospatial joins'],'Phase 3','vehicle positions, stops'),
 (8,'Replay and time travel','history','Scrub any hour of the last 7 days of the network on a map, from Iceberg tables',['Table format internals','Snapshot reads'],'Phase 3','bronze and silver snapshots'),
 (4,'Ask the network','psychology','A command-line analyst: Claude writes read-only SQL over the public data, held to a 30-question eval',['LLM tool use','Semantic layer','Guardrails','Evals'],'Phase 4','the public gold extract only')]
G=26; CW=(W-4-G)/2; CH=(H-4-G)/2
for i,(n,t,ic,what,skills,ph,reads) in enumerate(cards):
    x=(i%2)*(CW+G); y=(i//2)*(CH+G)
    d.rounded_rectangle([x,y,x+CW,y+CH],radius=16,fill='white',outline=HAIR,width=3)
    d.rounded_rectangle([x,y,x+CW,y+104],radius=16,fill=TEAL); d.rectangle([x,y+80,x+CW,y+104],fill=TEAL)
    d.ellipse([x+24,y+24,x+80,y+80],fill='white'); s=str(n); w=d.textlength(s,font=f(34,True)); d.text((x+52-w/2,y+30),s,font=f(34,True),fill=TEAL)
    d.text((x+98,y+26),t,font=f(38,True),fill='white')
    paste(im,ic,'white',56,x+CW-82,y+24)
    yy=y+128
    for l in wrap(what,f(32),CW-60): d.text((x+30,yy),l,font=f(32),fill=INK); yy+=44
    paste(im,'database',BODY,30,x+30,y+CH-238); d.text((x+70,y+CH-240),'Reads: '+reads,font=f(28),fill=BODY)
    yy=y+CH-170; d.text((x+30,yy),'SKILLS IT PROVES',font=f(24,True),fill=TEAL); yy+=40; cx=x+30
    for sk in skills:
        w=d.textlength(sk,font=f(26,True))+36
        if cx+w>x+CW-30: break
        d.rounded_rectangle([cx,yy,cx+w,yy+46],radius=23,fill=PALE); d.text((cx+18,yy+8),sk,font=f(26,True),fill=TEAL); cx+=w+12
    lbl={'Phase 3':'Live on the dashboard','Phase 4':'Live as a CLI'}[ph]; pw=d.textlength(lbl,font=f(24,True))+30; d.rounded_rectangle([x+CW-30-pw,y+CH-56,x+CW-30,y+CH-20],radius=18,fill='#2E6B66')
    d.text((x+CW-30-pw+15,y+CH-52),lbl,font=f(24,True),fill='white')
im.save(A+'project/mvp-cards.png'); print(W,H)
