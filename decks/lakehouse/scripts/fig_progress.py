"""Phase 0 checklist grouped by workstream: each column holds its done and pending tasks, so pending work shows where it sits.
Source: repo STATUS.md checklist (17 of 19 ticked at 82e200b, 19 Nov: D-024, D-025; gate rows ticked at c37969f, 28 Nov: D-058) and the 18 Nov progress snapshot."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; SOFT='#F4F5F6'
TEAL='#2E6B66'; OCHRE='#896521'; PALE='#F6F0E3'; BLUE='#32658A'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
def wrap(d,text,font,width):
    out=[]; line=''
    for w in text.split():
        t=(line+' '+w).strip()
        if d.textlength(t,font=font)<=width: line=t
        else: out.append(line); line=w
    return out+[line]
# (task, done, due, need)
GROUPS=[('Setup','engineering',[('Repo scaffold, Docker Compose, CI',1),('API token guide',1),('API key in .env (Mike)',1),('Decisions log',1),('Open decisions settled (D-014)',1),('Plan received and reconciled (D-019)',1)]),
 ('Collector','stream',[('Polling: positions 15 s, trips 30 s, backoff',1),('Fetch-time stamps, dedupe, gzip landing',1),('First live run: 6 paths return 200',1),('Timetable and alerts collected',1),('Light rail (L1) and ferries live: 70% (D-025)',1)]),
 ('Hosting','cloud',[('VM bootstrap script and deploy guide',1),('AWS t3.small in Sydney, 80 GB disk',1),('Collector on the always-on host',1)]),
 ('Checks and quota','query_stats',[('Capture and freshness checks, stuck-feed warning',1),('24-hour quota and size report tool',1),('Commit the 24-hour report: 46%, 0 rejections (D-024)',1)]),
 ('Gate','flag',[('A clean week at 99% capture: lowest feed 99.84%',1),('Gate passed 28 Nov, recorded as a decision',1)])]
W,H=2400,924; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
# legend and overall bar on top
x=0; paste(im,'check_circle',TEAL,32,x,6); d.text((x+42,4),'Done',font=f(30),fill=INK); x+=42+d.textlength('Done',font=f(30))+40
# all 19 done since 28 Nov: the pending key is dropped
t='19 of 19 done'; tw=d.textlength(t,font=f(32,True)); bx1=W-4; bx0=bx1-560
d.text((bx0-tw-24,2),t,font=f(32,True),fill=INK)
for i in range(19):
    xx=bx0+i*(bx1-bx0)/19; d.rounded_rectangle([xx+3,8,xx+(bx1-bx0)/19-3,38],radius=6,fill=TEAL if i<19 else PALE,outline=None if i<19 else OCHRE,width=2)
gap=24; cw=(W-4-gap*4)/5; top=70; LH=36; CB=704
for gi,(name,ic,items) in enumerate(GROUPS):
    x0=gi*(cw+gap); nd=sum(1 for it in items if it[1]); n=len(items); allok=nd==n
    c=TEAL if allok else OCHRE
    d.rounded_rectangle([x0,top,x0+cw,CB],radius=14,fill='white',outline=HAIR,width=3)
    d.rounded_rectangle([x0,top,x0+cw,top+96],radius=14,fill=c); d.rectangle([x0,top+70,x0+cw,top+96],fill=c)
    try: paste(im,ic,'white',40,x0+18,top+14)
    except Exception: paste(im,'schedule','white',40,x0+18,top+14)
    d.text((x0+70,top+14),name,font=f(34,True),fill='white')
    d.text((x0+20,top+60),f'{nd} of {n} done' if not allok else f'All {n} done',font=f(26),fill='white')
    y=top+116
    for it in items:
        lines=wrap(d,it[0],f(28,it[1]==0),cw-80)
        if it[1]:
            paste(im,'check_circle',TEAL,28,x0+18,y+4)
            for j,l in enumerate(lines): d.text((x0+56,y+j*LH),l,font=f(28),fill=INK)
            y+=len(lines)*LH+14
        else:
            need=wrap(d,it[3],f(25),cw-56)
            bh=len(lines)*LH+50+len(need)*32+16
            d.rounded_rectangle([x0+12,y-6,x0+cw-12,y-6+bh],radius=10,fill=PALE,outline=OCHRE,width=3)
            d.rounded_rectangle([x0+24,y+6,x0+44,y+26],radius=5,outline=OCHRE,width=3)
            for j,l in enumerate(lines): d.text((x0+56,y+j*LH),l,font=f(28,True),fill=INK)
            yy=y+len(lines)*LH+2; d.text((x0+28,yy),it[2],font=f(26,True),fill=OCHRE); yy+=40
            for j,l in enumerate(need): d.text((x0+28,yy+j*32),l,font=f(25),fill=BODY)
            y+=bh+12
    print(name,y)
# after the gate
y0=CB+24; d.rounded_rectangle([0,y0,W-4,H-4],radius=14,fill=SOFT)
paste(im,'arrow_forward' if False else 'layers',BLUE,40,24,y0+24); d.text((76,y0+24),'Now: Phase 1, build the lakehouse',font=f(32,True),fill=BLUE)
NEXT=[('Worker','An always-on light worker builds bronze and silver from raw files'),('Bench','Redpanda and Spark run on demand on the same feeds'),('Host','Choose the host for after the AWS credits end')]
nw=(W-4-48-40)/3
for i,(k,t) in enumerate(NEXT):
    xx=24+i*(nw+20); d.text((xx,y0+88),k,font=f(28,True),fill=INK)
    for j,l in enumerate(wrap(d,t,f(27),nw-130)[:2]): d.text((xx+120,y0+88+j*36),l,font=f(27),fill=BODY)
im.save(A+'project/progress-overview.png'); print(W,H)
