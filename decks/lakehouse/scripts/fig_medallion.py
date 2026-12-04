"""Appendix: how data changes form, as one medallion box with bronze, silver and gold stacked as horizontal bands.
Colour has a role: grey = source data, plum = compute step, bronze/silver/gold = lakehouse layer, blue = products.
Bronze and silver follow repo 83592ba docs/7_data_model.md (sizes: p50 from docs/reports/quota-24h.md, 24 h to 18 Nov); gold dimensions are a proposed star schema.
Canvas 2400x1012 fills the full-width box when the slide has no subtitle."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from diag import *
W,H=2400,1012
C=Canvas(W,H); d=C.d
TINT={BRONZE:'#F8F1EA',SILVER:'#F1F3F5',GOLD:'#FBF6EA'}
P=14   # inner padding everywhere
DGOLD='#6E520A'
def table(x0,y0,x1,name,grain,cols,c,fill='white',ns=20,hmin=0,icon=None,style=None):
    """style: 'fact' solid gold, 'dim' outlined lookup, 'mart' dark gold output; None = layer default."""
    h=max(hmin,42+(28 if grain else 0)+len(cols)*27+8)
    hc,tc,bw=c,'white',2
    if style=='fact': fill,bw='#FFF6DF',3
    if style=='mart': hc,c,fill,bw=DGOLD,DGOLD,'#F6EDD6',3
    C.box(x0,y0,x1,y0+h,c,fill=fill,w=bw,r=10)
    if style=='dim':
        d.line([(x0+2,y0+36),(x1-2,y0+36)],fill=c,width=2); tc=c
    else:
        d.rounded_rectangle([x0,y0,x1,y0+36],radius=10,fill=hc); d.rectangle([x0,y0+22,x1,y0+36],fill=hc)
    tx=x0+10
    if icon: C.icon(icon,tc,24,x0+10,y0+6); tx=x0+42
    d.text((tx,y0+5),name,font=f(ns,True),fill=tc)
    y=y0+44
    if grain: C.text(x0+12,y,grain,19,c,True); y+=28
    for t in cols: C.text(x0+12,y,t,17,INK,code=True); y+=27
    return y0+h
def stepgroups(x0,y0,x1,y1,title,icon,groups):
    C.box(x0,y0,x1,y1,PLUM,fill='white',w=2,r=10)
    d.rounded_rectangle([x0,y0,x1,y0+38],radius=10,fill=PLUM); d.rectangle([x0,y0+24,x1,y0+38],fill=PLUM)
    C.icon(icon,'white',24,x0+10,y0+7); d.text((x0+42,y0+6),title,font=f(20,True),fill='white')
    y=y0+48
    for g,items in groups:
        C.text(x0+14,y,g.upper(),16,PLUM,True); d.line([(x0+14+C.tw(g.upper(),f(16,True))+10,y+10),(x1-14,y+10)],fill='#D9C9D5',width=2); y+=26
        for t in items: C.text(x0+14,y,'• '+t,20,INK); y+=28
        y+=6
def stepbox(x0,y0,x1,y1,title,icon,items):
    C.box(x0,y0,x1,y1,PLUM,fill='white',w=2,r=10)
    d.rounded_rectangle([x0,y0,x1,y0+38],radius=10,fill=PLUM); d.rectangle([x0,y0+24,x1,y0+38],fill=PLUM)
    C.icon(icon,'white',24,x0+10,y0+7); d.text((x0+42,y0+6),title,font=f(20,True),fill='white')
    lh=28; y=y0+48   # same line spacing in every step box
    for t in items: C.text(x0+14,y,'• '+t,20,INK); y+=lh
def panel(x0,y0,x1,y1,t,c,ic):
    C.box(x0,y0,x1,y1,c,fill='white',w=3,r=16); C.header(x0,y0,x1,t,c,46,24,ic)
# legend
x=0
for t,c in [('Source data',SLATE),('Compute step',PLUM),('Bronze',BRONZE),('Silver',SILVER),('Gold',GOLD),('Products',BLUE)]:
    d.rounded_rectangle([x,4,x+26,28],radius=6,fill=c); C.text(x+36,3,t,22,BODY); x+=36+C.tw(t,f(22))+34
C.text(x,3,'Lines join facts to dimensions on keys',22,BODY)
TOP,BOT=44,H-2
# ---- raw snapshots panel
R0,R1=0,300
panel(R0,TOP,R1,BOT,'Raw snapshots',SLATE,'download') if False else panel(R0,TOP,R1,BOT,'Raw snapshots',SLATE,'public')
raw=[('VehiclePosition','directions_bus','one per vehicle',['trip descriptor','vehicle, lat, lon','timestamp','bus p50 288 kB']),
     ('TripUpdate','schedule','one per trip',['trip descriptor','stop_time_update[]','  stop, arrival','bus p50 4.7 MB']),
     ('Alert','warning','one per alert',['cause, effect','informed_entity[]','active_period[]','467 kB']),
     ('Static GTFS zip','calendar_month','one per version',['routes, trips, stops','stop_times','calendar, shapes','286 MB'])]
avail=BOT-P-(TOP+46+P)-3*P; th=avail/4; y=TOP+46+P
for n,ic,g,cols in raw: table(R0+P,y,R1-P,n,g,cols,SLATE,SOFT,19,hmin=th,icon=ic); y+=th+P
# ---- medallion box
MX0,MX1=R1+24,2108
panel(MX0,TOP,MX1,BOT,'Medallion lakehouse: Apache Iceberg tables on object storage',SLATE,'layers')
C.logo('logos/iceberg.png',MX1-P,TOP+9,28,right=True) if False else None
LX=MX0+P; LW=150; SX=LX+LW+P; SW=345; TX=SX+SW+44; TX1=MX1-P
bt0=TOP+46+P; hb=[192,192]; gap=P
B=(bt0,bt0+hb[0]); S=(B[1]+gap,B[1]+gap+hb[1]); G=(S[1]+gap,BOT-P)
for (n,c,sub),(y0,y1) in zip([('Bronze',BRONZE,'As landed'),('Silver',SILVER,'One row per fact'),('Gold',GOLD,'Star schema')],[B,S,G]):
    d.rounded_rectangle([LX,y0,TX1,y1],radius=14,fill=TINT[c],outline=c,width=3)
    d.rounded_rectangle([LX,y0,LX+LW,y1],radius=14,fill=c); d.rectangle([LX+LW-16,y0,LX+LW,y1],fill=c)
    C.text(LX+16,y0+16,n,32,'white',True); C.para(LX+16,y0+60,sub,LW-28,20,'white',lh=26,bold=True)
# bronze
stepbox(SX,B[0]+P,SX+SW,B[1]-P,'Land: collector','engineering',['Writes the exact bytes','Skips repeats by sha256','One manifest row per poll','Partitioned by feed, hour'])
bt=[('raw_feed_snapshot','one row per changed poll',['feed, fetched_at','header_timestamp','payload (bytes), sha256']),
    ('poll_manifest','one row per poll',['fetched_at, status','outcome, latency_ms','size_bytes']),
    ('static_gtfs_zip','one row per version',['zip bytes, sha256','fetched_at'])]
tw=(TX1-P-TX-2*16)/3
for i,(n,g,cols) in enumerate(bt): table(TX+i*(tw+16),B[0]+P,TX+i*(tw+16)+tw,n,g,cols,BRONZE,hmin=hb[0]-2*P)
# silver
stepbox(SX,S[0]+P,SX+SW,S[1]-P,'Parse: light worker','sync',['Decode, TfNSW-tolerant proto','Explode lists; keep changes','Key on (trip_id, start_date)','Alerts as versions (SCD2)'])
st=[('vehicle_position','vehicle × report',['vehicle_id, ts','trip_id','lat, lon']),
    ('stop_prediction','trip × stop × change',['trip_id, stop_id','observed_at','pred_arrival']),
    ('trip_status','trip × change',['scheduled','added','cancelled']),
    ('alert, alert_scope','alert × version',['alert_id, version','route, stop, trip']),
    ('timetable_*','per version',['routes, trips','stops, stop_times','calendar, shapes'])]
sw=(TX1-P-TX-4*14)/5
for i,(n,g,cols) in enumerate(st): table(TX+i*(sw+14),S[0]+P,TX+i*(sw+14)+sw,n,g,cols,SILVER,SOFT if n=='timetable_*' else 'white',19,hmin=hb[1]-2*P)
# gold: step + star
stepgroups(SX,G[0]+P,SX+SW,G[1]-P,'Model: dbt on DuckDB','account_tree',[('Conform',['Match live trips to the timetable','Route and stop dims as SCD2']),('Facts',['Infer the arrival at each stop','Gaps between consecutive buses','Classify: ran, cancelled, never seen','Bucket predictions by lead time']),('Marts',['Roll up by route, hour and day']),('Tests',['Unique, not null, fresh'])])
C.logo('logos/dbt.png',SX+P,G[1]-P-44,28); C.logo('logos/duckdb.png',SX+SW-P,G[1]-P-42,24,right=True)
gy0,gy1=G
fw=340; fg=(TX1-P-TX-3*fw)/2
order=[('fct_headway','consecutive buses × stop',['observed_gap','scheduled_gap, bunched']),
       ('fct_trip_outcome','scheduled trip × day',['outcome, confidence','first_seen, last_seen']),
       ('fct_prediction_error','trip × stop × lead time',['predicted, actual','lead bucket, error_s'])]
fh=42+28+2*27+8; fyc=(gy0+gy1)/2; ft=fyc-fh/2; fb=fyc+fh/2; fx=[]
for i,(n,g,cols) in enumerate(order):
    x0=TX+i*(fw+fg); fx.append((x0,x0+fw)); table(x0,ft,x0+fw,n,g,cols,GOLD,style='fact')
dh=42+2*27+8; dw=300
def dcard(n,cols,xc,y0,scd=False):
    table(xc-dw/2,y0,xc+dw/2,n,None,cols,GOLD,'white',19,style='dim')
    if scd:
        w=C.tw('SCD2',f(16,True))+16; d.rounded_rectangle([xc+dw/2-w-8,y0+7,xc+dw/2-8,y0+29],radius=6,fill=GOLD); C.text(xc+dw/2-8-w/2,y0+18,'SCD2',16,'white',True,anchor='mm')
    return y0,y0+dh
def dot(x,y): d.ellipse([x-7,y-7,x+7,y+7],fill=GOLD)
LWD=4
top=gy0+P+6; bot=gy1-P-6-dh
mid01=(fx[0][1]+fx[1][0])/2; mid12=(fx[1][1]+fx[2][0])/2
for n,cols,xc,(a,b) in [('dim_route',['route_id, mode, name','valid_from, valid_to'],mid01,(0,1)),('dim_trip',['trip_id, start_date','route_id, direction'],mid12,(1,2))]:
    y0,y1=dcard(n,cols,xc,top,scd=(n=='dim_route')); yl=(y1+ft)/2
    xa=fx[a][1]-70; xb=fx[b][0]+70
    d.line([(xa,ft),(xa,yl),(xb,yl),(xb,ft)],fill=GOLD,width=LWD); d.line([(xc,y1),(xc,yl)],fill=GOLD,width=LWD)
    dot(xa,ft); dot(xb,ft); dot(xc,y1)
xs=mid01+40; xd=mid12-40
y0s,_=dcard('dim_stop',['stop_id, name, lat, lon','valid_from, valid_to'],xs-60,bot,scd=True)
y0d,_=dcard('dim_date',['service_date','weekday, hour'],xd+60,bot)
yS=fb+(y0s-fb)*0.35; yD=fb+(y0s-fb)*0.7
xa=fx[0][0]+90; xb=fx[2][1]-90
d.line([(xa,fb),(xa,yS),(xb,yS),(xb,fb)],fill=GOLD,width=LWD); d.line([(xs-60,yS),(xs-60,y0s)],fill=GOLD,width=LWD)
for p in [(xa,fb),(xb,fb),(xs-60,y0s)]: dot(*p)
xa2=fx[0][0]+40; xm=(fx[1][0]+fx[1][1])/2; xb2=fx[2][1]-40
d.line([(xa2,fb),(xa2,yD),(xb2,yD),(xb2,fb)],fill=GOLD,width=LWD); d.line([(xm,fb),(xm,yS-10)],fill=GOLD,width=LWD)
# fct_trip_outcome's date link passes the stop line: hop it
d.arc([xm-10,yS-10,xm+10,yS+10],90,270,fill=GOLD,width=LWD); d.line([(xm,yS+10),(xm,yD)],fill=GOLD,width=LWD)
d.line([(xd+60,yD),(xd+60,y0d)],fill=GOLD,width=LWD)
for p in [(xa2,fb),(xb2,fb),(xm,fb),(xd+60,y0d)]: dot(*p)
# arrows: raw -> bronze, compute steps chain down
C.arrow([(R1+2,B[0]+hb[0]/2),(LX-2,B[0]+hb[0]/2)],SLATE,5,hs=12)
for (u,v) in [(B,S),(S,G)]:
    xa=SX+SW/2; C.arrow([(xa,u[1]-P),(xa,v[0]+P-2)],PLUM,5,hs=12)
# ---- products panel
P0,P1=MX1+24,W-2
panel(P0,TOP,P1,BOT,'Products',BLUE,'dashboard')
prods=[('dashboard','Public dashboard'),('directions_bus','Ghost-trip tracker'),('analytics','Bunching radar'),('location_on','Map replay'),('query_stats','Prediction accuracy'),('psychology','AI analyst')]
py0=TOP+46+P; py1=G[0]-40; ph=(py1-py0-5*12)/6
for i,(ic,t) in enumerate(prods):
    y=py0+i*(ph+12); C.box(P0+P,y,P1-P,y+ph,BLUE,w=2,r=10); C.icon(ic,BLUE,30,P0+P+12,y+(ph-30)/2); C.text(P0+P+52,y+ph/2,t,20,INK,anchor='lm')
C.arrow([((P0+P1)/2,G[0]+44),((P0+P1)/2,py1+6)],BLUE,4,hs=11)
C.text(P0+P,G[0]+4,'Marts',22,DGOLD,True)
mh=(G[1]-P-(G[0]+50)-P)/2
y=table(P0+P,G[0]+50,P1-P,'route_honesty','route × hour × day',['share by outcome','ran, cancelled,','never seen'],GOLD,'#FBF6EA',19,hmin=mh,style='mart')+P
table(P0+P,y,P1-P,'route_reliability','route × day × hour',['on-time %','excess wait','ghost rate'],GOLD,'#FBF6EA',19,hmin=mh,style='mart')
C.arrow([(TX1+2,fyc),(P0+P-2,fyc)],DGOLD,5,hs=12)
C.im.save(A+'project/medallion-etl.png'); print('ok')
