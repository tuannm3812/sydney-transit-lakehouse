"""Detailed architecture, left to right: sources, collector (live), stream, lakehouse bronze and silver, gold marts, products;
with orchestration, quality and replay bands below. As built, 28 Dec 2026: every part is live. Teal marks what runs all day, blue the storage and
products, plum the one-day benchmark; layers in metal colours.
Follows D-023 (light worker; Redpanda + Spark as on-demand benchmark) and docs/7_data_model.md. --plain writes a README copy without third-party logos.
Sources: docs/2_architecture.md, docs/17_workflow.md, D-025, D-061, D-069, D-083, D-086, D-089, D-090."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from colours import mode_badge
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; SOFT='#F4F5F6'
TEAL='#2E6B66'; BLUE='#32658A'; GREY='#6B7681'; BRONZE='#9C6430'; SILVER='#7A858F'; GOLD='#A27C10'; PLUM='#825578'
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
for t,c,fl in [('Runs all day',TEAL,True),('Built nightly',GOLD,True),('Served to readers',BLUE,True),('Run once, as a benchmark',PLUM,False)]:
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
    for k,m in enumerate(['Bus','Trains','Metro','Light rail','Ferries']): mode_badge(im,m,x+16+k*52,T+124,42)
lines(x+16,T+180 if LOGOS else T+80,['12 feeds: bus, trains, metro, light rail and ferries','Positions every 15 to 30 s','Trip updates every 30 s','Service Alerts every 60 s','Static timetable checked every 6 h','GTFS-realtime protobuf, 60,000 calls a day'],cw-32)
# 2 collector
x=card(1,'Collector',TEAL,'Live',True); logo('logos/python.png',x+16,T+72,40); logo('logos/aws.png',x+cw-16,T+76,32,right=True)
cy=T+124 if LOGOS else T+76
chip(x+16,cy,'Live on EC2 since 17 Nov',TEAL,True)
lines(x+16,cy+52,['Python on AWS EC2 t3.small, Docker Compose','Global rate limit; backs off on 429 and 5xx','Skips unchanged snapshots by sha256','Lands gzipped raw protobuf by feed, date and hour, plus a poll manifest'],cw-32,col=INK)
d.text((x+16,B-48),'41,764 calls a day, 70%',font=f(24,True),fill=TEAL)
# 3 light worker + benchmark
x=card(2,'Light worker',TEAL,'Live',True); logo('logos/python.png',x+16,T+72,40); logo('logos/duckdb.png',x+cw-16,T+74,34,right=True)
cy=T+124 if LOGOS else T+76
chip(x+16,cy,'Commits every 30 s',TEAL,True)
yy=lines(x+16,cy+52,['Reads the landed raw snapshots','Builds bronze and silver live','Python, DuckDB, PyIceberg'],cw-32,col=INK)
bx=yy+4; d.rounded_rectangle([x+12,bx,x+cw-12,B-14],radius=10,fill=SOFT,outline=PLUM,width=2)
d.text((x+26,bx+10),'Benchmark, one day',font=f(23,True),fill=PLUM)
if LOGOS:
    w=logo('logos/redpanda.png',x+26,bx+46,32); logo('logos/spark.png',x+26+w+14,bx+46,32); ty=bx+90
else: ty=bx+46
lines(x+26,ty,['Redpanda and Spark on the same feeds: the same tables, 6 to 7 times the memory'],cw-52,fs=22,gap=0)
# 4 lakehouse
x=card(3,'Lakehouse tables',BLUE,'Phase 1'); logo('logos/iceberg.png',x+16,T+72,38)
cy=T+124 if LOGOS else T+76
chip(x+16,cy,'Apache Iceberg',BLUE,True)
yy=cy+50
for nm,c,items in [('Bronze',BRONZE,['snapshot: one row per','raw file']),('Silver',SILVER,['vehicle_position','stop_prediction','trip_status','alert, timetable_*'])]:
    hgt=40+len(items)*34+12
    d.rounded_rectangle([x+12,yy,x+cw-12,yy+hgt],radius=10,fill='white',outline=c,width=3)
    d.rounded_rectangle([x+12,yy,x+130,yy+36],radius=10,fill=c); d.text((x+26,yy+4),nm,font=f(24,True),fill='white')
    for j,t in enumerate(items): d.text((x+24,yy+44+j*34),t,font=f(23),fill=INK)
    yy+=hgt+16
# 5 gold
x=card(4,'Gold tables',GOLD,'Phase 2'); logo('logos/dbt.png',x+16,T+72,36); logo('logos/duckdb.png',x+cw-16,T+72,36,right=True)
cy=T+124 if LOGOS else T+76
chip(x+16,cy,'Daily, 10:30 am Sydney',GOLD,True)
lines(x+16,cy+52,['Trip outcomes: ran, cancelled, partial or never seen','Ghost trips','Headways and bunching','Stop arrivals and delay','Quality results for every test','Built by dbt on DuckDB, one service day at a time'],cw-32,col=INK)
# 6 products
x=card(5,'Products',BLUE,'Live')
chip(x+16,T+76,'Public, updated daily',BLUE,True)
yy=T+136
for ic,t in [('directions_bus','Ghost-trip tracker'),('analytics','Bunching radar'),('schedule','Punctuality'),('location_on','Map replay, last 7 days'),('newspaper','Daily brief'),('query_stats','Data quality page'),('psychology','AI analyst (CLI)')]:
    paste(im,ic,BLUE,34,x+16,yy); d.text((x+60,yy+2),t,font=f(25),fill=INK); yy+=54
for i in range(N-1): arrow(i)
# bands
bands=[('Orchestration','account_tree',GREY,'Cron on the host starts the nightly build and the noon publish; GitHub Actions then rebuilds the site on Cloudflare Pages','Daily'),
 ('Quality and monitoring','check_circle',TEAL,'A watch every 5 minutes with phone alerts, dbt tests on every build, and a guard that stops a failed build being published','Every 5 min'),
 ('Replay and recovery','sync',BLUE,'Raw snapshots go to S3 every hour and stay the source of truth: a replayed day matched the live tables, 672 of 672 table-hours','Hourly')]
by=B+20; bh=(H-4-by-2*12)/3
for t,ic,c,txt,ph in bands:
    d.rounded_rectangle([0,by,W-4,by+bh],radius=12,fill=SOFT); d.rectangle([0,by+8,8,by+bh-8],fill=c)
    paste(im,ic,c,34,24,by+(bh-34)/2); d.text((72,by+(bh-30)/2-2),t,font=f(28,True),fill=c)
    d.text((440,by+(bh-28)/2),txt,font=f(25),fill=INK)
    pw=d.textlength(ph,font=f(22,True))+28; chip(W-30-pw,by+(bh-34)/2,ph,c,False)
    by+=bh+12
im.save(A+('project/architecture-detail.png' if LOGOS else 'project/architecture-readme.png')); print(W,H)
