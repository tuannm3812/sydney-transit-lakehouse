"""Detailed architecture, left to right: sources, collector (live), stream, lakehouse bronze and silver, gold marts, products;
with orchestration, quality and replay bands below. Live parts in teal, Phase 1 in blue, later phases grey; layers in metal colours.
Follows D-023 (light worker; Redpanda + Spark as on-demand benchmark) and docs/7_data_model.md. --plain writes a README copy without third-party logos.
Sources: plan §Architecture and stack, §Data model; repo docs/2_architecture.md, D-013, D-017 to D-020."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from colours import mode_badge
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; SOFT='#F4F5F6'
TEAL='#2E6B66'; BLUE='#32658A'; GREY='#6B7681'; BRONZE='#9C6430'; SILVER='#7A858F'; GOLD='#A27C10'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
LOGOS='--plain' not in sys.argv
W,H=2400,924; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
def logo(path,x,y,h,right=False):
    if not LOGOS: return 0
    L=Image.open(A+path).convert('RGBA'); L=L.crop(L.getbbox()); w=int(L.width*h/L.height); L=L.resize((w,int(h)),Image.LANCZOS)
    im.paste(L,(int(x-w if right else x),int(y)),L); return w
def wrap(text,font,width):
    out=[]; line=''
    for w in text.split():
        t=(line+' '+w).strip()
        if d.textlength(t,font=font)<=width: line=t
        else: out.append(line); line=w
    return out+[line]
def lines(x,y,items,width,fs=24,col=BODY,gap=8):
    for it in items:
        for j,l in enumerate(wrap(it,f(fs),width)): d.text((x,y),l,font=f(fs),fill=col); y+=fs+8
        y+=gap
    return y
def chip(x,y,t,c,filled):
    w=d.textlength(t,font=f(22,True))+28
    if filled: d.rounded_rectangle([x,y,x+w,y+34],radius=17,fill=c); d.text((x+14,y+4),t,font=f(22,True),fill='white')
    else: d.rounded_rectangle([x,y,x+w,y+34],radius=17,fill='white',outline=c,width=3); d.text((x+14,y+4),t,font=f(22,True),fill=c)
# legend row
x=0
for t,c,fl in [('Live now',TEAL,True),('Phase 1, next',BLUE,False),('Phase 2 to 4, later',GREY,False)]:
    chip(x,4,t,c,fl); x+=d.textlength(t,font=f(22,True))+48
d.text((x+10,6),'Bronze, silver and gold mark the lakehouse layers',font=f(24),fill=BODY)
N=6; ag=46; cw=(W-4-ag*(N-1))/N; T=60; B=596
cols=[]
for i in range(N): cols.append(i*(cw+ag))
def card(i,title,c,phase,live=False):
    x=cols[i]; d.rounded_rectangle([x,T,x+cw,B],radius=14,fill='#EDF4F3' if live else 'white',outline=c,width=4 if live else 3)
    d.rounded_rectangle([x,T,x+cw,T+58],radius=14,fill=c); d.rectangle([x,T+40,x+cw,T+58],fill=c)
    d.text((x+16,T+12),title,font=f(29,True),fill='white')
    return x
def arrow(i,label=None):
    x=cols[i]+cw+4; y=T+(B-T)/2
    d.line([(x,y),(x+ag-14,y)],fill='#89949D',width=5); d.polygon([(x+ag-8,y),(x+ag-22,y-11),(x+ag-22,y+11)],fill='#89949D')
# 1 sources
x=card(0,'TfNSW Open Data',GREY,None)
if LOGOS:
    logo('project/tfnsw/tfnsw-logo.png',x+16,T+72,36)
    for k,m in enumerate(['Bus','Trains','Metro']): mode_badge(im,m,x+16+k*52,T+124,42)
lines(x+16,T+180 if LOGOS else T+80,['Bus, trains and metro','Vehicle positions every 15 s','Trip updates every 30 s','Service Alerts every 60 s','Static timetable checked every 6 h','GTFS-realtime protobuf, 60,000 calls a day'],cw-32)
# 2 collector
x=card(1,'Collector',TEAL,'Live',True); logo('logos/python.png',x+16,T+72,40); logo('logos/aws.png',x+cw-16,T+76,32,right=True)
cy=T+124 if LOGOS else T+76
chip(x+16,cy,'Live on EC2 since 17 Nov',TEAL,True)
lines(x+16,cy+52,['Python on AWS EC2 t3.small, Docker Compose','Global rate limit; backs off on 429 and 5xx','Skips unchanged snapshots by sha256','Lands gzipped raw protobuf by feed, date and hour, plus a poll manifest'],cw-32,col=INK)
d.text((x+16,B-48),'About 27,400 calls a day',font=f(24,True),fill=TEAL)
# 3 light worker + benchmark
x=card(2,'Light worker',BLUE,'Phase 1'); logo('logos/python.png',x+16,T+72,40); logo('logos/duckdb.png',x+cw-16,T+74,34,right=True)
cy=T+124 if LOGOS else T+76
chip(x+16,cy,'Phase 1, always on',BLUE,False)
yy=lines(x+16,cy+52,['Reads the landed raw snapshots','Builds bronze and silver live','Python, DuckDB, PyIceberg'],cw-32)
bx=yy+4; d.rounded_rectangle([x+12,bx,x+cw-12,B-14],radius=10,fill=SOFT,outline=BLUE,width=2)
d.text((x+26,bx+10),'Benchmark, on demand',font=f(23,True),fill=BLUE)
if LOGOS:
    w=logo('logos/redpanda.png',x+26,bx+46,32); logo('logos/spark.png',x+26+w+14,bx+46,32); ty=bx+90
else: ty=bx+46
lines(x+26,ty,['Redpanda and Spark Streaming on the same feeds'],cw-52,fs=22,gap=0)
# 4 lakehouse
x=card(3,'Lakehouse tables',BLUE,'Phase 1'); logo('logos/iceberg.png',x+16,T+72,38)
cy=T+124 if LOGOS else T+76
chip(x+16,cy,'Iceberg on object storage',BLUE,False)
yy=cy+50
for nm,c,items in [('Bronze',BRONZE,['raw snapshots, landing now','poll manifest']),('Silver',SILVER,['vehicle_position','stop_prediction','trip_status','alert, timetable_*'])]:
    hgt=40+len(items)*34+12
    d.rounded_rectangle([x+12,yy,x+cw-12,yy+hgt],radius=10,fill='white',outline=c,width=3)
    d.rounded_rectangle([x+12,yy,x+130,yy+36],radius=10,fill=c); d.text((x+26,yy+4),nm,font=f(24,True),fill='white')
    for j,t in enumerate(items): d.text((x+24,yy+44+j*34),t,font=f(23),fill=INK)
    yy+=hgt+16
# 5 gold
x=card(4,'Gold tables',GOLD,'Phase 2'); logo('logos/dbt.png',x+16,T+72,36); logo('logos/duckdb.png',x+cw-16,T+72,36,right=True)
cy=T+124 if LOGOS else T+76
chip(x+16,cy,'Phase 2',GREY,False)
lines(x+16,cy+52,['trip_outcome: ran, cancelled or never seen','route_honesty','headway: bunching','prediction_error','Built by dbt on DuckDB'],cw-32,col=INK)
# 6 products
x=card(5,'Products',GREY,'Phases 3 to 4')
chip(x+16,T+80,'Phases 3 to 4',GREY,False)
yy=T+136
for ic,t in [('directions_bus','Ghost-trip tracker'),('analytics','Bunching radar'),('location_on','Map replay'),('dashboard','Public dashboard'),('psychology','AI analyst, text-to-SQL')]:
    paste(im,ic,GREY,34,x+16,yy); d.text((x+60,yy+2),t,font=f(25),fill=INK); yy+=62
for i in range(N-1): arrow(i)
# bands
bands=[('Orchestration','account_tree',GREY,'Dagster or GitHub Actions cron runs dbt builds, Iceberg compaction and snapshot expiry','Phases 1 to 2'),
 ('Quality and monitoring','check_circle',TEAL,'Live: capture and freshness checks, stuck-feed warning.  Later: dbt tests, dq_results table, public quality page','Live, then Phase 2'),
 ('Replay and recovery','sync',BLUE,'Raw snapshots stay the source of truth, so either path can replay them and rebuild silver and gold','Phase 1')]
by=B+20; bh=(H-4-by-2*12)/3
for t,ic,c,txt,ph in bands:
    d.rounded_rectangle([0,by,W-4,by+bh],radius=12,fill=SOFT); d.rectangle([0,by+8,8,by+bh-8],fill=c)
    paste(im,ic,c,34,24,by+(bh-34)/2); d.text((72,by+(bh-30)/2-2),t,font=f(28,True),fill=c)
    d.text((440,by+(bh-28)/2),txt,font=f(26),fill=INK)
    pw=d.textlength(ph,font=f(22,True))+28; chip(W-30-pw,by+(bh-34)/2,ph,c,c==TEAL and ph.startswith('Live'))
    by+=bh+12
im.save(A+('project/architecture-detail.png' if LOGOS else 'project/architecture-readme.png')); print(W,H)
