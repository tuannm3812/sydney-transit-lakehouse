"""Appendix: one detail figure per medallion layer (bronze, silver, gold).
Layout: tables panel on top (cards sized to content, layer visual in the free space), compute steps as a chevron
pipeline along the bottom with tool logos; bronze alone keeps a sources panel on the left.
Sources: repo 83592ba docs/7_data_model.md (silver/gold grain, keys, gold rules), collector/landing.py PollRecord (manifest columns),
docs/2_architecture.md (raw layout), D-006, D-020, D-021; per-feed on-disk MB/day from docs/reports/quota-24h.md (D-024).
The silver change-only panel is measured (docs/reports/profile-20261118.md, 34ec863). Gold dimensions and fct_/dim_ names are the deck's proposed star schema.
Canvas 1806x1000 fits the figure_evidence box with a subtitle and no figure title."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from diag import *
from PIL import Image
from colours import MODE
W,H=1806,1000; TOP=48; P=18
TINT={BRONZE:'#F8F1EA',SILVER:'#F1F3F5',GOLD:'#FBF6EA'}
DGOLD='#6E520A'
def card(C,d,lc,x0,y,x1,h,name,grain,key,cols,prop,icon=None,style=None):
    hc=DGOLD if style=='mart' else lc
    body={'fact':'#FFF6DF','mart':'#F6EDD6'}.get(style,'white')
    C.box(x0,y,x1,y+h,hc,fill=body,w=3 if style else 2,r=10)
    if prop:
        for a,b in [((x0+6,y+1),(x1-6,y+1)),((x0+6,y+h-1),(x1-6,y+h-1)),((x0+1,y+12),(x0+1,y+h-12)),((x1-1,y+12),(x1-1,y+h-12))]:
            C.arrow([a,b],'white',4,dash=True,head=False)
        tc=lc; d.line([(x0+2,y+46),(x1-2,y+46)],fill=lc,width=2)
    else:
        d.rounded_rectangle([x0,y,x1,y+46],radius=10,fill=hc); d.rectangle([x0,y+32,x1,y+46],fill=hc); tc='white'
    tx=x0+12
    if icon: C.icon(icon,tc,28,x0+10,y+9); tx=x0+46
    d.text((tx,y+8),name,font=f(26,True),fill=tc)
    yy=y+56; C.text(x0+14,yy,'grain: '+grain,23,hc,True); yy+=36
    for t in cols:
        bx=x0+14
        if t[:3] in ('PK ','FK '):
            tag=t[:2]; t=t[3:]; bc=DGOLD if tag=='PK' else LINE
            d.rounded_rectangle([bx,yy+2,bx+40,yy+26],radius=6,fill=bc); C.text(bx+20,yy+14,tag,16,'white',True,anchor='mm'); bx+=50
        C.text(bx,yy,t,23,INK,code=True); yy+=33
def ch(cd): return 48+36+len(cd[3])*33+14
def logos(C,names,xr,y,h=30):
    for n in reversed(names): w=C.logo('logos/'+n+'.png',xr,y,h,right=True); xr-=w+22
def frame(C,d,layer,lc,R0,TB,logo_names):
    C.box(R0,TOP,W-2,TB,lc,fill=TINT[lc],w=3,r=16); C.header(R0,TOP,W-2,layer+' tables',lc,50,27,'layers')
    lw=C.tw('x',f(10))*0; L=Image.open(A+'logos/iceberg.png').convert('RGBA'); L=L.crop(L.getbbox()); w=int(L.width*26/L.height)
    d.rounded_rectangle([W-2-16-w-24,TOP+8,W-2-16,TOP+42],radius=8,fill='white'); C.logo('logos/iceberg.png',W-2-16-12,TOP+12,26,right=True)
def strip(C,d,R0,SY,name,steps,logo_names):
    C.panel(R0,SY,W-2,H-2,name,PLUM,'engineering',h=50,size=27)
    xr=W-2-14; 
    for n in reversed(logo_names):
        w=C.logo('logos/'+n+'.png',xr-0,SY+11,28,right=True); xr-=w+18
    # chevron pipeline
    n=len(steps); x0=R0+P; x1=W-2-P; y0=SY+50+P-2; y1=H-2-P+2; ym=(y0+y1)/2; tip=34; sw=(x1-x0+tip*(n-1))/n
    for k,t in enumerate(steps):
        a=x0+k*(sw-tip); b=a+sw
        pts=[(a,y0),(b-tip,y0),(b,ym),(b-tip,y1),(a,y1)]
        if k>0: pts.append((a+tip,ym))
        if k==n-1: pts=[(a,y0),(b,y0),(b,y1),(a,y1),(a+tip,ym)]
        fill=['#F3EAF0','#EADBE5'][k%2]
        d.polygon(pts,fill=fill,outline=PLUM); 
        tx=a+(tip+14 if k>0 else 16)
        d.ellipse([tx,y0+12,tx+34,y0+46],fill=PLUM); C.text(tx+17,y0+29,str(k+1),21,'white',True,anchor='mm')
        C.para(tx+44,y0+12,t,sw-tip-(tip+14 if k>0 else 16)-52,23,INK,lh=29)
SH=176; SY=H-2-SH; TB=SY-36

def legend(C,d,items,proposed,lc):
    x=0
    for t,c in items:
        d.rounded_rectangle([x,4,x+28,30],radius=6,fill=c); C.text(x+40,3,t,24,BODY); x+=40+C.tw(t,f(24))+34
    if proposed: d.rounded_rectangle([x,4,x+28,30],radius=6,fill='white',outline=lc,width=3); C.text(x+40,3,'Dashed = proposed in this deck',24,BODY); x+=40+C.tw('Dashed = proposed in this deck',f(24))+34
    return x

# ======================= BRONZE =======================
C=Canvas(W,H); d=C.d
legend(C,d,[('Source data',SLATE),('Compute step',PLUM),('Bronze tables',BRONZE)],False,BRONZE)
A0,A1=0,300; R0=338
C.panel(A0,TOP,A1,H-2,'Comes in',SLATE,'database',h=50,size=27)
y=TOP+50+P; C.logo('project/tfnsw/tfnsw-logo.png',A0+P,y,40); y+=58
for k,m in enumerate(['Bus','Trains','Metro']): C.badge(m,A0+P+k*62,y,48)
y+=62; C.text(A0+P,y,'12 feeds, polled every',22,BODY); y+=36
for ic,t,v in [('directions_bus','positions','15 s'),('schedule','trip updates','30 s'),('warning','alerts','60 s'),('calendar_month','timetable','6 h')]:
    C.icon(ic,SLATE,28,A0+P,y+2); C.text(A0+P+38,y,t,23,INK); C.text(A1-P,y,v,23,INK,True,anchor='ra'); y+=38
y+=14; d.line([(A0+P,y),(A1-P,y)],fill=HAIR,width=2); y+=18
C.text(A0+P,y,'Per day, 8 feeds (24 h report)',22,BODY); y+=34
C.text(A0+P,y,'15.8 GB',44,INK,True); y+=52; C.text(A0+P,y,'received',22,BODY); y+=36
C.arrow([(A0+P+40,y),(A0+P+40,y+34)],OCHRE,4,hs=11); C.text(A0+P+64,y+4,'gzip',22,OCHRE,True); y+=44
C.text(A0+P,y,'4.9 GB',44,INK,True); y+=52; C.text(A0+P,y,'on disk',22,BODY); y+=40
C.para(A0+P,y,'Each poll returns the whole network, not just what changed.',A1-A0-2*P,22,BODY,lh=28)
frame(C,d,'Bronze',BRONZE,R0,TB,[])
cards=[('raw_feed_snapshot','one changed snapshot','',['PK feed','PK sha256','fetched_at','header_timestamp','entity_count','payload  (protobuf bytes)','path'],False,'storage'),
       ('static_gtfs_zip','one published timetable','',['PK sha256','fetched_at','etag, last_modified','zip  (routes, trips, ...)'],False,'calendar_month'),
       ('poll_manifest','one poll attempt','',['PK feed','PK fetched_at','status','outcome','  new, unchanged, error','latency_ms','size_bytes, stored_bytes','FK sha256','header_timestamp','entity_count','path','error','headers  (limit-related)'],False,'check_box')]
ytop=TOP+50+P; cw=(W-2-R0-4*P)/3
hA=max(ch(cards[0]),ch(cards[1]))
for k in range(2): card(C,d,BRONZE,R0+P+k*(cw+P),ytop,R0+P+k*(cw+P)+cw,hA,*cards[k])
card(C,d,BRONZE,R0+P+2*(cw+P),ytop,W-2-P,TB-P-ytop,*cards[2])
# per-feed volume chart in free space under the two short cards
cx0=R0+P; cx1=R0+P+2*cw+P; cy0=ytop+hA+P; cy1=TB-P
C.box(cx0,cy0,cx1,cy1,HAIR,fill='white',w=2,r=10)
C.text(cx0+16,cy0+12,'What lands on disk each day, by feed (MB, after gzip)',23,INK,True)
feeds=[('Bus trip updates',3376,MODE['Bus']),('Timetable zips',860,SLATE),('Bus positions',401,MODE['Bus']),('Train trip updates',85,MODE['Trains']),
       ('Train positions',85,MODE['Trains']),('Service alerts',75,SLATE),('Metro trip updates',52,MODE['Metro']),('Metro positions',9,MODE['Metro'])]
by=cy0+52; rh=(cy1-12-by)/len(feeds); lx=cx0+16; bx0=cx0+250; bx1=cx1-110; mx=3376
for k,(t,v,c) in enumerate(feeds):
    yy=by+k*rh; C.text(lx,yy+rh/2,t,20,BODY,anchor='lm')
    d.rounded_rectangle([bx0,yy+5,bx0+max(4,(bx1-bx0)*v/mx),yy+rh-5],radius=4,fill=c)
    C.text(bx0+max(4,(bx1-bx0)*v/mx)+10,yy+rh/2,f'{v:,}',20,INK,True,anchor='lm')
strip(C,d,R0,SY,'Collector, then light worker',['Stamp fetched_at in UTC','Hash; skip a repeat','Gzip, write by feed, date, hour','Log every poll','Register as Iceberg'],['python','aws'])
my=SY+50+(SH-50)/2; C.arrow([(A1+3,my),(R0-3,my)],LINE,5,hs=14)
C.arrow([(R0+60,SY-2),(R0+60,TB+3)],LINE,5,hs=14)
C.im.save(A+'project/layer-bronze.png')

# ======================= SILVER =======================
C=Canvas(W,H); d=C.d
legend(C,d,[('Compute step',PLUM),('Silver tables',SILVER)],False,SILVER)
R0=0; frame(C,d,'Silver',SILVER,R0,TB,[])
cols=[[('vehicle_position','vehicle × report','',['PK vehicle_id','PK vehicle_timestamp','trip_id, start_date','route_id','lat, lon','occupancy'],False,'location_on'),
       ('trip_status','trip × change','',['PK trip_id, start_date','PK observed_at','status','  scheduled, added, cancelled'],False,'directions_bus')],
      [('stop_prediction','trip × stop × change','',['PK trip_id, start_date','PK stop_id','PK observed_at','predicted_arrival','predicted_departure'],False,'schedule'),
       ('alert, alert_scope','alert × version','',['PK alert_id','PK version','cause, effect, text','active_period','scope_type','  route, stop or trip'],False,'warning')],
      [('timetable_*','one published version','',['PK version  (zip sha256)','routes, trips, stops','stop_times, calendar, shapes'],False,'calendar_month')]]
ytop=TOP+50+P; cw=(W-2-4*P)/3
for j,cs in enumerate(cols[:2]):
    x0=P+j*(cw+P); hs=[ch(c) for c in cs]; ex=(TB-P-ytop-P*(len(cs)-1)-sum(hs))/len(cs); y=ytop
    for c,h in zip(cs,hs): card(C,d,SILVER,x0,y,x0+cw,h+ex,*c); y+=h+ex+P
x0=P+2*(cw+P); x1=W-2-P; h=ch(cols[2][0]); card(C,d,SILVER,x0,ytop,x1,h,*cols[2][0])
# measured change-only saving (docs/reports/profile-20261118.md)
import math
py0=ytop+h+P; py1=TB-P; C.box(x0,py0,x1,py1,SILVER,fill='white',w=2,r=10)
C.text(x0+16,py0+12,'Change-only saving, measured',23,INK,True)
C.text(x0+16,py0+42,'rows per snapshot ÷ rows that changed',20,BODY)
HRS=[('8 am','#3B528B'),('2 pm','#21918C'),('3 am','#5EC962')]
kx=x0+16; ky=py0+76
for lab,col in HRS:
    d.ellipse([kx,ky+3,kx+18,ky+21],fill=col); C.text(kx+26,ky,lab,20,BODY); kx+=C.tw(lab,f(20))+60
feeds=[('Train trip updates',[6.2,10.2,27.4],'6–27×'),('Bus trip updates',[2.0,3.4,5.8],'2–3.4× by day'),('Bus positions',[1.2,1.2,1.1],'1.2×, keep all')]
ax0=x0+28; ax1=x1-28; lx=lambda v: ax0+(ax1-ax0)*math.log10(v)/math.log10(30)
ry=ky+44
for name,vals,lab in feeds:
    C.text(ax0,ry,name,21,INK,True); C.text(ax1,ry,lab,21,INK,True,anchor='ra'); yb=ry+44
    d.line([(ax0,yb),(ax1,yb)],fill=HAIR,width=2)
    d.line([(lx(min(vals)),yb),(lx(max(vals)),yb)],fill=LINE,width=6)
    for v,(lab2,col) in zip(vals,HRS): r=10; d.ellipse([lx(v)-r,yb-r,lx(v)+r,yb+r],fill=col,outline='white',width=2)
    ry+=84
for v in (1,3,10,30): xx=lx(v); C.text(xx,ry-14,f'{v}×',18,BODY,anchor='ma')
strip(C,d,R0,SY,'Light worker parse',['Decode with a tolerant proto','Explode entities and stop updates','Drop positions that did not move','Keep a prediction only if it changed','Version alerts; unpack timetables'],['python','duckdb'])
C.arrow([(60,SY-2),(60,TB+3)],LINE,5,hs=14)
C.im.save(A+'project/layer-silver.png')

# ======================= GOLD =======================
C=Canvas(W,H); d=C.d
legend(C,d,[('Compute step',PLUM),('Gold tables',GOLD),('Products',BLUE)],True,GOLD)
R0=0; frame(C,d,'Gold',GOLD,R0,TB,[])
facts=[('fct_trip_outcome','scheduled trip × day','',['FK trip_sk','FK date_sk','outcome','  ran, cancelled, never seen','confidence','first_seen, last_seen'],False,'check_circle','fact'),
       ('fct_prediction_error','trip × stop × lead time','',['FK trip_sk','FK stop_sk','predicted, actual','lead_bucket','  0-2, 2-5, 5-10, 10-20 min'],False,'query_stats','fact'),
       ('fct_headway','consecutive buses × stop','',['FK route_sk','FK stop_sk','observed_gap','timetabled_gap','bunched  < 1/3 timetabled'],False,'directions_bus','fact')]
dims=[('dim_date','service day','',['PK date_sk','service_date','weekday'],True,'calendar_month',None),
      ('dim_trip','timetabled trip','',['PK trip_sk','trip_id, start_date','direction'],True,'schedule',None),
      ('dim_stop','stop version, SCD2','',['PK stop_sk','stop_id, lat, lon','valid_from, valid_to'],True,'location_on',None),
      ('dim_route','route version, SCD2','',['PK route_sk','route_id, mode','valid_from, valid_to'],True,'hub',None)]
marts=[('route_honesty','route × hour × day','',['share ran','share cancelled','share never seen'],False,'analytics','mart'),
       ('route_reliability','route × hour × day','',['on-time %','excess wait','ghost rate'],False,'dashboard','mart')]
JOINS=[('fct_trip_outcome','dim_date',0.3,0,1),('fct_trip_outcome','dim_trip',0.7,-40,0),('fct_prediction_error','dim_trip',0.3,40,2),('fct_prediction_error','dim_stop',0.7,-40,0),('fct_headway','dim_stop',0.3,40,2),('fct_headway','dim_route',0.7,0,1)]
ytop=TOP+50+P; RW=430; L1=W-2-P-RW-P; GAP=70
hf=ch(facts[0]); hd=ch(dims[0])+10
boxes={}
for row,hh,yy in [(facts,hf,ytop),(dims,hd,ytop+hf+GAP)]:
    n=len(row); cw=(L1-P-P*(n-1))/n
    for k,cd in enumerate(row): bx0=P+k*(cw+P); boxes[cd[0]]=(bx0,yy,bx0+cw,yy+hh); card(C,d,GOLD,bx0,yy,bx0+cw,hh,*cd)
lanes=[ytop+hf+16,ytop+hf+34,ytop+hf+52]
for fn,dn,off,doff,ln in JOINS:
    fx0,_,fx1,fy1=boxes[fn]; dx0,dy0,dx1,_=boxes[dn]; xf=fx0+(fx1-fx0)*off; xd=(dx0+dx1)/2+doff; ly=lanes[ln]
    C.arrow([(xf,fy1+1),(xf,ly),(xd,ly),(xd,dy0-1)],DGOLD,3,head=False); d.ellipse([xd-6,dy0-8,xd+6,dy0+4],fill=DGOLD); d.ellipse([xf-5,fy1-3,xf+5,fy1+7],fill=DGOLD)
# marts right, then products
mx0=W-2-P-RW; y=ytop
py0=ytop+hf+GAP+hd+P; ex=(py0-P-ytop-P-sum(ch(m) for m in marts))/2
for m in marts: h=ch(m)+ex; card(C,d,GOLD,mx0,y,W-2-P,h,*m); y+=h+P
C.arrow([(L1+2,ytop+hf/2),(mx0-3,ytop+hf/2)],DGOLD,4,hs=12)
# space under dims: products strip across the left area
py0=ytop+hf+GAP+hd+P; py1=TB-P
pr=[('dashboard','Public dashboard'),('directions_bus','Ghost-trip tracker'),('hub','Bunching radar'),('query_stats','Prediction accuracy'),('psychology','AI analyst')]
C.box(P,py0,W-2-P,py1,BLUE,fill='#EEF3F7',w=2,r=10)
C.text(P+16,(py0+py1)/2,'Read by',23,BLUE,True,anchor='lm'); C.logo('logos/duckdb.png',P+120,(py0+py1)/2-13,26)
px=P+250; pw=(W-2-P-16-px-12*(len(pr)-1))/len(pr)
for ic,t in pr:
    d.rounded_rectangle([px,py0+10,px+pw,py1-10],radius=8,fill='white',outline=BLUE,width=2); C.icon(ic,BLUE,28,px+12,(py0+py1)/2-14); C.text(px+50,(py0+py1)/2,t,21,INK,anchor='lm'); px+=pw+12
strip(C,d,R0,SY,'dbt on DuckDB',['Match live trips to the timetable','Classify each trip with a confidence','Measure gaps between buses','Score predictions by lead time','Roll up to marts; test every model'],['dbt','duckdb'])
C.arrow([(60,SY-2),(60,TB+3)],LINE,5,hs=14)
C.im.save(A+'project/layer-gold.png'); print('ok', py0, py1, y)
