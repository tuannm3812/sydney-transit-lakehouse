"""Appendix: full target architecture. Left column flows down (sources, collector, raw zone); the centre is one lakehouse box
with bronze, silver and gold stacked as horizontal bands; products on the right; control along the bottom.
Colour has a role: grey = source and storage, plum = compute, bronze/silver/gold = layers, blue = products, ochre = control.
Follows repo 83592ba docs/2_architecture.md, docs/7_data_model.md, D-007, D-019 to D-023; SLAs from the plan.
Canvas 2400x1012 fills the full-width box when the slide has no subtitle."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from diag import *
W,H=2400,1012
C=Canvas(W,H); d=C.d
TINT={BRONZE:'#F8F1EA',SILVER:'#F1F3F5',GOLD:'#FBF6EA'}
P=14
# legend
x=0
def sw(c):
    global x; d.rounded_rectangle([x,4,x+26,28],radius=6,fill=c); x+=32
def lab(t):
    global x; C.text(x+4,3,t,22,BODY); x+=4+C.tw(t,f(22))+34
sw(SLATE); lab('Source and storage'); sw(PLUM); lab('Compute'); sw(BRONZE); sw(SILVER); sw(GOLD); lab('Lakehouse layers'); sw(BLUE); lab('Products'); sw(OCHRE); lab('Control')
C.arrow([(x,16),(x+50,16)],PLUM,3,dash=True,hs=9); C.text(x+60,3,'On-demand benchmark',22,BODY)
def chip(x,y,t,c,size=19,fill='white'): return C.chip(x,y,t,c,size,True,fill)
def panel(x0,y0,x1,y1,t,c,ic,fill='white'):
    C.box(x0,y0,x1,y1,c,fill=fill,w=3,r=16); C.header(x0,y0,x1,t,c,46,24,ic)
TOP=44; MB=820   # main area bottom; control strip below
# ---- left column
L0,L1=0,520
panel(L0,TOP,L1,286,'TfNSW feeds',SLATE,'public')
C.logo('project/tfnsw/tfnsw-logo.png',L0+P,TOP+58,32)
for k,m in enumerate(['Bus','Trains','Metro']): C.badge(m,L1-P-(3-k)*46+6,TOP+55,38)
feeds=[('Vehicle positions','15 s'),('Trip updates','30 s'),('Service alerts','60 s'),('Static timetable','6 h')]
fw=(L1-L0-3*P)/2
for i,(n,cad) in enumerate(feeds):
    x0=L0+P+(i%2)*(fw+P); y0=TOP+108+(i//2)*62
    C.box(x0,y0,x0+fw,y0+52,SLATE,fill=SOFT,w=2,r=8); C.text(x0+12,y0+26,n,20,INK,True,anchor='lm'); C.text(x0+fw-12,y0+26,cad,19,BODY,anchor='rm')
C.arrow([(L1/2,286),(L1/2,312)],SLATE,5,hs=11)
panel(L0,314,L1,572,'Collector',PLUM,'engineering')
C.logo('logos/python.png',L1-100,322,30); C.logo('logos/aws.png',L1-P,328,22,right=True)
rows=[['Scheduler','Rate limiter','GET, backoff'],['sha256: skip repeats','Write + manifest']]
for r,items in enumerate(rows):
    ws=[C.tw(t,f(20))+28 for t in items]; gapx=(L1-L0-2*P-sum(ws))/(len(items)-1)
    xx=L0+P; y0=314+62+r*72
    for k,t in enumerate(items):
        C.box(xx,y0,xx+ws[k],y0+50,PLUM,w=2,r=8); C.text(xx+ws[k]/2,y0+25,t,20,INK,anchor='mm')
        if k<len(items)-1: C.arrow([(xx+ws[k]+3,y0+25),(xx+ws[k]+gapx-3,y0+25)],PLUM,3,hs=9)
        xx+=ws[k]+gapx
C.text(L0+P,314+218,'Docker Compose; about 41,800 of 60,000 calls a day',19,BODY)
C.arrow([(L1/2,572),(L1/2,598)],SLATE,5,hs=11)
panel(L0,600,L1,MB,'Raw zone',SLATE,'storage')
items=['*.pb.gz','manifest *.jsonl','*.zip']
ws=[C.tw(t,f(19,code=True))+20 for t in items]; gapx=(L1-L0-2*P-sum(ws))/2; xx=L0+P
for k,t in enumerate(items): chip(xx,600+62,t,SLATE); xx+=ws[k]+gapx
y_=C.para(L0+P,600+108,'Files by feed, date and hour',L1-2*P,20,lh=26)+8
for ic,t in [('dns','VM disk keeps the last 3 days'),('cloud','Object storage keeps every file for replay')]:
    C.icon(ic,SLATE,28,L0+P,y_); C.text(L0+P+38,y_+3,t,20,INK); y_+=36
# ---- lakehouse box
S0=W-2-330; X0,X1=L1+64,S0-64
panel(X0,TOP,X1,MB,'Lakehouse: Apache Iceberg tables on object storage',SLATE,'layers')
C.logo('logos/iceberg.png',X1-P,TOP+9,28,right=True) if False else None
LX=X0+P; LW=140; WX=LX+LW+P; WW=370; CX=WX+WW+44; UX=X1-P-340; CX1=UX-P
y0=TOP+46+P; bh=[196,224]; gap=P
by=[y0,y0+bh[0]+gap,y0+bh[0]+gap+bh[1]+36]; bh.append(MB-P-by[2])
for (n,c,sub),yy,h in zip([('Bronze',BRONZE,'Raw, as landed'),('Silver',SILVER,'Clean facts'),('Gold',GOLD,'Answers')],by,bh):
    d.rounded_rectangle([LX,yy,CX1 if n!='Gold' else X1-P,yy+h],radius=14,fill=TINT[c],outline=c,width=3)
    d.rounded_rectangle([LX,yy,LX+LW,yy+h],radius=14,fill=c); d.rectangle([LX+LW-16,yy,LX+LW,yy+h],fill=c)
    C.text(LX+14,yy+14,n,30,'white',True); C.para(LX+14,yy+56,sub,LW-24,19,'white',lh=24,bold=True)
# light worker spans bronze + silver
wy0=by[0]+P; wy1=by[1]+bh[1]-P
C.box(WX,wy0,WX+WW,wy1,PLUM,fill='white',w=3,r=12); C.header(WX,wy0,WX+WW,'Light worker',PLUM,40,22,'sync')
C.logo('logos/python.png',WX+P,wy0+52,28); C.logo('logos/duckdb.png',WX+WW-P,wy0+56,22,right=True)
for k,t in enumerate(['Decode with a TfNSW-tolerant proto','Explode nested lists into rows','Keep changes only','Write Iceberg tables (PyIceberg)']):
    C.text(WX+16,wy0+96+k*30,'• '+t,19,INK)
bx0,bx1,bxy0,bxy1=WX+12,WX+WW-12,wy0+230,wy1-12
def dash(p0,p1):
    (xa,ya),(xb,yb)=p0,p1; L=max(abs(xb-xa),abs(yb-ya))
    for i in range(0,int(L),18):
        a=i/L; b=min(1,(i+9)/L); d.line([(xa+(xb-xa)*a,ya+(yb-ya)*a),(xa+(xb-xa)*b,ya+(yb-ya)*b)],fill=PLUM,width=2)
for p0,p1 in [((bx0,bxy0),(bx1,bxy0)),((bx0,bxy1),(bx1,bxy1)),((bx0,bxy0),(bx0,bxy1)),((bx1,bxy0),(bx1,bxy1))]: dash(p0,p1)
C.text(bx0+12,bxy0+12,'Benchmark, on demand',19,PLUM,True)
C.logo('logos/redpanda.png',bx0+12,bxy0+48,26); C.text(bx0+46,bxy0+50,'Redpanda',19,INK)
C.arrow([(bx0+142,bxy0+62),(bx0+174,bxy0+62)],PLUM,3,hs=7); C.logo('logos/spark.png',bx0+182,bxy0+48,26); C.text(bx0+250,bxy0+50,'Streaming',19,INK)
C.text(bx0+12,bxy0+92,'Same feeds; compare latency, cost, ops',18,BODY)
gy=by[2]
C.box(WX,gy+P,WX+WW,gy+bh[2]-P,PLUM,fill='white',w=3,r=12); C.header(WX,gy+P,WX+WW,'dbt models + tests',PLUM,40,22,'account_tree')
C.logo('logos/dbt.png',WX+P,gy+P+52,26); C.logo('logos/duckdb.png',WX+WW-P,gy+P+54,22,right=True)
for k,t in enumerate(['Match live trips to the timetable','Headways, trip outcomes, errors','Incremental by service date','Tests gate it; docs feed the analyst']):
    C.text(WX+16,gy+P+90+k*28,'• '+t,19,INK)
def row(y,title,groups,c,right=None):
    R_=right or CX1
    C.text(CX,y,title,21,c,True); yy=y+40
    for items,fill in groups:
        xx=CX
        for t in items:
            w=C.tw(t,f(19,code=True))+20
            if xx+w>R_-P: xx=CX; yy+=46
            chip(xx,yy,t,c,19,fill); xx+=w+12
        yy+=46
row(by[0]+18,'Append only, partitioned by feed and hour',[(['raw_feed_snapshot','poll_manifest','static_gtfs_zip'],'white')],BRONZE)
row(by[1]+18,'One row per change',[(['vehicle_position','stop_prediction','trip_status','alert','alert_scope','timetable_*'],'white')],SILVER)
row(gy+18,'Star schema: 3 facts, 4 dimensions, 2 marts',[(['fct_trip_outcome','fct_headway','fct_prediction_error'],'white'),(['dim_route','dim_trip','dim_stop','dim_date'],'#FFFDF7'),(['route_honesty','route_reliability'],'white')],GOLD,right=X1-P)
C.text(X1-2*P,gy+bh[2]-P-12,'Every table in detail: next slide',19,BODY,anchor='rb')
for k in range(2): C.arrow([(WX+WW+2,by[k]+bh[k]/2),(CX-8,by[k]+bh[k]/2)],PLUM,4,hs=10)
C.arrow([(WX+WW+2,gy+bh[2]/2),(CX-8,gy+bh[2]/2)],PLUM,4,hs=10)
C.arrow([(CX+120,by[1]+bh[1]+1),(CX+120,gy-1)],SILVER,5,hs=12)
# upkeep column
C.box(UX,by[0],X1-P,by[1]+bh[1],SLATE,fill=SOFT,w=2,r=12)
C.text(UX+16,by[0]+14,'Storage and upkeep',22,SLATE,True)
ups=[('storage','zstd Parquet, partitioned by service date and mode'),('sync','Compaction and snapshot expiry on a schedule'),('history','Snapshots give time travel and rollback'),('cloud','Raw files move to a cheaper class after 30 days'),('database','DuckDB reads the tables in place'),('schedule','Gold built nightly from 10:30 am Sydney')]
slot=(by[1]+bh[1]-P-(by[0]+52))/len(ups); y=by[0]+50
for ic,t in ups:
    C.icon(ic,SLATE,30,UX+16,y+6); C.para(UX+58,y+2,t,X1-P-UX-72,19,INK,lh=24); y+=slot
C.arrow([(L1,710),(L1+32,710),(L1+32,by[0]+bh[0]/2),(LX-1,by[0]+bh[0]/2)],SLATE,5,hs=12)
# ---- products

panel(S0,TOP,W-2,MB,'Products',BLUE,'dashboard')
C.box(S0+P,TOP+46+P,W-2-P,TOP+46+P+52,BLUE,fill='#EEF3F7',w=2,r=10); C.logo('logos/duckdb.png',S0+P+12,TOP+46+P+14,24); C.text(S0+P+130,TOP+46+P+26,'query engine',19,BODY,anchor='lm')
prods=[('dashboard','Public dashboard'),('directions_bus','Ghost-trip tracker'),('analytics','Bunching radar'),('location_on','Map replay'),('query_stats','Prediction accuracy'),('psychology','AI analyst, text-to-SQL'),('check_circle','Data-quality page')]
py0=TOP+46+P+52+P; ph=(MB-P-py0-6*12)/7
for i,(ic,t) in enumerate(prods):
    y=py0+i*(ph+12); C.box(S0+P,y,W-2-P,y+ph,BLUE,w=2,r=10); C.icon(ic,BLUE,32,S0+P+14,y+(ph-32)/2); C.text(S0+P+58,y+ph/2,t,20,INK,anchor='lm')
C.arrow([(X1-P,gy+bh[2]/2),(S0-1,gy+bh[2]/2)],GOLD,5,hs=12)
# ---- control strip
cy0=MB+40; cw=(W-2-2*P)/3
ctl=[('Orchestration',OCHRE,'account_tree',['Dagster or GitHub Actions cron','Raw upload and dbt builds','Compaction, snapshot expiry']),
     ('Quality checks',OCHRE,'check_circle',['Capture at least 99% an hour','Queryable in 60 s; stuck feeds','Schema drift and dbt tests']),
     ('Platform and recovery',SLATE,'history',['Docker Compose on one VM','CI on GitHub Actions','Raw replays rebuild silver, gold'])]
for i,(t,c,ic,its) in enumerate(ctl):
    x0=i*(cw+P); d.rounded_rectangle([x0,cy0,x0+cw,H-2],radius=12,fill=SOFT); d.rectangle([x0,cy0+8,x0+8,H-10],fill=c)
    C.icon(ic,c,32,x0+22,cy0+14); C.text(x0+64,cy0+16,t,24,c,True)
    for k,s_ in enumerate(its):
        C.text(x0+26+(k%2)*(cw/2-10),cy0+62+(k//2)*36,'• '+s_,20,INK)
for xx in [270,1000,1500]: C.arrow([(xx,cy0),(xx,MB+2)],OCHRE,3,dash=True,hs=8)
C.im.save(A+'project/architecture-full.png'); print('ok')
