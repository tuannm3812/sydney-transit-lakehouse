"""Detailed milestone timeline: 8 weeks, phase bands with gates, lanes by work type, skill tags, status and a 'we are here' pin."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; RED='#B23A2E'; SOFT='#F4F5F6'
BLUE='#32658A'; PLUM='#825578'; OCHRE='#896521'; TEAL='#2E6B66'; SLATE='#526174'
LIGHT={BLUE:'#E6EEF5',PLUM:'#F2EAF0',OCHRE:'#F6F0E3',TEAL:'#E8F2F0'}
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
W,H=2464,990; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
LX=262; x0,x1=LX,W-6; ww=(x1-x0)/5; X=lambda wk: x0+wk*ww
for k in range(5):
    d.rectangle([X(k)+2,0,X(k+1)-2,36],fill=SOFT); t=f'Week {k+1}  ·  {(16+7*k-1)%30+1} {"Nov" if 16+7*k<=30 else "Dec"}'; w=d.textlength(t,font=f(25)); d.text((X(k)+(ww-w)/2,4),t,font=f(25),fill=BODY)
d.text((10,59),'Gates passed',font=f(25,True),fill=INK)
# gates on their real dates (phases overlapped, so no phase bands here; slide 31 draws those)
d.line([(X(0)+4,74),(X(5)-4,74)],fill=HAIR,width=4)
for name,when,day,c,left in [('Phase 0','28 Nov',12.5,SLATE,True),('Phase 1','29 Nov',13.5,SLATE,False),('Phase 2','7 Dec',21.5,SLATE,True),('Phase 3','9 Dec',23.5,SLATE,False),('Launch-ready','19 Dec',33.5,BLUE,True)]:
    gx=X(day/7); d.polygon([(gx,60),(gx+14,74),(gx,88),(gx-14,74)],fill=c)
    n,w=f(25,True),f(24); tw=d.textlength(name+' ',font=n)+d.textlength(when,font=w)+16; tx=gx-tw-14 if left else gx+20
    d.rectangle([tx-4,58,tx+tw-4,92],fill='white'); d.text((tx,59),name,font=n,fill=c); d.text((tx+d.textlength(name+' ',font=n),60),when,font=w,fill=BODY)
lanes=[('Ingest and streaming','stream',BLUE,2),('Storage and modelling','database',PLUM,1),('Quality, cost and ops','query_stats',OCHRE,2),('Products and AI','psychology',TEAL,2)]
LT=124; P=110; LANE=[]; y=LT
for nm,ic,c,rows in lanes:
    h=rows*P+12; LANE.append(y); d.rectangle([0,y,W-6,y+h-6],fill=LIGHT[c]); d.rectangle([0,y,8,y+h-6],fill=c)
    d.rounded_rectangle([22,y+14,66,y+58],radius=10,fill=c); paste(im,ic,'white',34,27,y+19)
    words=nm.split(' '); d.text((78,y+8),' '.join(words[:2]),font=f(29,True),fill=c); d.text((78,y+44),' '.join(words[2:]),font=f(29,True),fill=c)
    y+=h
BOT=y-6
for k in range(1,5):
    for yy in range(LT,BOT,14): d.line([(X(k),yy),(X(k),yy+6)],fill='#C5CCD3',width=2)
def ms(lane,a,b,row,title,sub,tag,status,tools=()):
    c=lanes[lane][2]; y=LANE[lane]+8+row*P; xa,xb=X(a)+7,X(b)-7
    if status=='done': d.rounded_rectangle([xa,y,xb,y+100],radius=12,fill=c); tc,sc='white','#EEF2F5'
    elif status=='run': d.rounded_rectangle([xa,y,xb,y+100],radius=12,fill='white',outline=c,width=5); tc,sc=INK,BODY
    else: d.rounded_rectangle([xa,y,xb,y+100],radius=12,fill='white',outline='#B9C0C7',width=2); tc,sc=INK,BODY
    right=xb-10; tlim=xb-8
    tw=d.textlength(title,font=f(28,True))
    if tag:
        gw=d.textlength(tag,font=f(20,True))+24; tx=xb-gw-10
        if xa+14+tw+10<tx: ty=y+11; right=tx-10
        else: ty=y+60; tlim=tx-6
        d.rounded_rectangle([tx,ty,tx+gw,ty+30],radius=15,fill='white',outline=c,width=2); d.text((tx+12,ty+3),tag,font=f(20,True),fill=c)
    d.text((xa+14,y+10),title,font=f(28,True),fill=tc)
    if sub and xa+14+tw+14+d.textlength(sub,font=f(23))<right: d.text((xa+14+tw+14,y+14),sub,font=f(23),fill=sc)
    tx=xa+12
    for t in tools:
        tick=status=='done' or t.startswith('+'); t=t.lstrip('+')
        w=d.textlength(t,font=f(20,True))+44
        if tx+w>tlim: break
        d.rounded_rectangle([tx,y+60,tx+w,y+90],radius=6,fill='white',outline=c if status!='plan' else '#C9D0D6',width=1)
        paste(im,'check_box' if tick else 'check_box_outline_blank',c,22,tx+6,y+64)
        d.text((tx+32,y+63),t,font=f(20,True),fill=c if status!='plan' else BODY); tx+=w+6
# Ingest and streaming
ms(0,0,13/7,0,'Collector','12 feeds on EC2','Python','done',('Docker','EC2'))
ms(0,13/7,3,0,'Light worker','live 29 Nov; gate passed','Lakehouse','done',('Iceberg','PyIceberg','S3 replay'))
ms(0,16/7,22/7,1,'Spark benchmark','done 7 Dec',None,'done',('Redpanda','Spark'))
ms(0,0,13/7,1,'Light rail and ferries','live 18 Nov, 70% of quota',None,'done',('GTFS-RT','quota budget'))
# Storage and modelling
ms(1,0,13/7,0,'Raw snapshots','~4.9 GB a day','Replay','done',('gzip','SHA-256'))
ms(1,13/7,22/7,0,'dbt gold marts','nightly; gate passed 7 Dec','Incremental','done',('dbt','incremental models','DuckDB'))
# Quality, cost and ops
ms(2,0,13/7,0,'SLA checks','daily, plus live alerts','Quality','done',('cron','pytest','CI'))
ms(2,0,13/7,1,'7-day capture run','gate passed 28 Nov',None,'done',('99% capture SLA','freshness p95'))
ms(2,16/7,5,0,'Long-term host','paid AWS or Hetzner, by mid-Jan','Cost','plan',('+AWS bill read','+prices checked'))
ms(2,16/7,25/7,1,'Public quality page','live 10 Dec','Quality','done',('dbt tests','public page'))
# Products and AI
ms(3,9/7,24/7,0,'Ghost trips, bunching radar','gate passed 9 Dec','Analytics','done',('maps','GTFS joins','Evidence'))
ms(3,24/7,27/7,0,'Dashboard','live 10 Dec',None,'done',('Pages',))
ms(3,3,34/7,1,'Text-to-SQL analyst','eval 18, 28, then 30 of 30','Applied AI','done',('LLM','text-to-SQL','eval set'))
ms(3,27/7,34/7,0,'Report, launch-ready','R4-01 Final; card ready 19 Dec',None,'done',('+README','+report','+portfolio card'))
t='Status at 28 Dec, after week 5'; px=W-6-d.textlength(t,font=f(24,True))-64  # the date falls after the last week drawn
d.rounded_rectangle([px,BOT+8,W-6,BOT+48],radius=20,fill=RED); paste(im,'location_on','white',30,int(px)+10,BOT+13)
d.text((px+46,BOT+15),t,font=f(24,True),fill='white')
# legend on top, right-aligned (kit: legends sit above the figure)
LG=Image.new('RGB',(W,40),'white'); ld=ImageDraw.Draw(LG); ly=6; lx=0
ld.text((lx,ly),'Status:',font=f(24,True),fill=INK); lx+=96
for lab,st in [('Done','done'),('Planned','plan')]:
    if st=='done': ld.rounded_rectangle([lx,ly,lx+40,ly+28],radius=6,fill=SLATE)
    elif st=='run': ld.rounded_rectangle([lx,ly,lx+40,ly+28],radius=6,outline=SLATE,width=4)
    else: ld.rounded_rectangle([lx,ly,lx+40,ly+28],radius=6,outline='#B9C0C7',width=2)
    ld.text((lx+50,ly-1),lab,font=f(24),fill=BODY); lx+=50+ld.textlength(lab,font=f(24))+36
ld.rounded_rectangle([lx,ly-1,lx+70,ly+29],radius=15,fill='white',outline=BLUE,width=2); ld.text((lx+13,ly+2),'Skill',font=f(20,True),fill=BLUE)
ld.text((lx+82,ly-1),'Skill shown',font=f(24),fill=BODY); lx+=82+ld.textlength('Skill shown',font=f(24))+36
paste(LG,'check_box',BLUE,26,lx,ly); ld.text((lx+32,ly-1),'Tool in use',font=f(24),fill=BODY); lx+=32+ld.textlength('Tool in use',font=f(24))+36
paste(LG,'check_box_outline_blank',BODY,26,lx,ly); ld.text((lx+32,ly-1),'Tool planned',font=f(24),fill=BODY); lx+=32+ld.textlength('Tool planned',font=f(24))+36
ld.polygon([(lx+12,ly+1),(lx+24,ly+13),(lx+12,ly+25),(lx,ly+13)],fill=SLATE); ld.text((lx+34,ly-1),'Gate',font=f(24),fill=BODY); lx+=34+ld.textlength('Gate',font=f(24))
OUT=Image.new('RGB',(W,H+50),'white'); OUT.paste(LG.crop((0,0,int(lx)+4,40)),(int(W-6-lx-4),0)); OUT.paste(im.crop((0,0,W,H)),(0,50))
OUT.save(A+'project/milestones.png'); print(W,H+50,BOT)
