"""Architecture with tech logos: live collector vs planned layers, one stat chip per layer."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+"/scripts")
from icons import paste
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'
TEAL='#2E6B66'; PLUM='#825578'; SLATE='#526174'; BLUE='#32658A'; OCHRE='#896521'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
W,H=1830,1014; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
def logo(name,cx,cy,mw,mh):
    lg=Image.open(A+'logos/'+name+'.png').convert('RGBA'); lg=lg.crop(lg.getbbox())
    s=min(mw/lg.width,mh/lg.height); lg=lg.resize((int(lg.width*s),int(lg.height*s)),Image.LANCZOS)
    im.paste(lg,(int(cx-lg.width/2),int(cy-lg.height/2)),lg)
def dashed_rect(b,c,w=3,dash=14,gap=10):
    x0,y0,x1,y1=b
    for x in range(int(x0),int(x1),dash+gap): d.line([(x,y0),(min(x+dash,x1),y0)],fill=c,width=w); d.line([(x,y1),(min(x+dash,x1),y1)],fill=c,width=w)
    for y in range(int(y0),int(y1),dash+gap): d.line([(x0,y),(x0,min(y+dash,y1))],fill=c,width=w); d.line([(x1,y),(x1,min(y+dash,y1))],fill=c,width=w)
def ctext(t,cx,y,font,fill):
    w=d.textlength(t,font=font); d.text((cx-w/2,y),t,font=font,fill=fill)
def chip(t,cx,y,c):
    w=d.textlength(t,font=f(24,True))+32; d.rounded_rectangle([cx-w/2,y,cx+w/2,y+42],radius=21,fill=c); ctext(t,cx,y+7,f(24,True),'white')
def arrow(x0,y,x1,c=SLATE):
    d.line([(x0,y),(x1-14,y)],fill=c,width=4); d.polygon([(x1,y),(x1-16,y-9),(x1-16,y+9)],fill=c)
# legend
d.rounded_rectangle([0,672,26,698],radius=6,outline=TEAL,width=4); d.text((38,670),'Live on AWS since 17 Nov',font=f(22,True),fill=TEAL)
dashed_rect([0,722,26,748],PLUM,3,7,5); d.text((38,720),'Planned',font=f(22,True),fill=PLUM)
T,B=80,590; MID=(T+B)/2
# sources
sx0,sx1=0,250
for i,(h,sub,c) in enumerate([('TfNSW realtime','11 feeds, 15 to 60 s',BLUE),('Static GTFS','timetable, every 6 h',SLATE),('Context','Opal, weather, events',OCHRE)]):
    y=T+i*175; d.rounded_rectangle([sx0,y,sx1,y+160],radius=12,outline=TEAL if i<2 else PLUM,width=3) if i<2 else dashed_rect([sx0,y,sx1,y+160],PLUM)
    d.rectangle([sx0+3,y+3,sx0+12,y+157],fill=c)
    d.text((sx0+26,y+30),h,font=f(28,True),fill=INK); d.text((sx0+26,y+84),sub,font=f(22),fill=BODY)
    arrow(sx1+4,y+80,300)
cols=[ # x0,x1,logos,title,lines,chip,live,colour
 (300,560,[('python',70),('aws',60)],'Collector',['Python on EC2','skips repeats by hash'],'about 41,800 calls a day',True,TEAL),
 (620,860,[('python',70),('redpanda',60)],'Light worker',['Always on, 2 GB;','Redpanda on demand'],'replays raw',True,PLUM),
 (920,1210,[('spark',70),('iceberg',58)],'Bronze and silver',['Worker writes;','Spark benchmark'],'exactly-once',True,PLUM),
 (1270,1530,[('dbt',58),('duckdb',50)],'Gold marts',['dbt on DuckDB,','Trino later'],'quality gate',True,PLUM)]
MED={'BRONZE':('#9A6334','raw protobuf'),'SILVER':('#7D8791','clean events'),'GOLD':('#A8822A','marts')}
def medal(x0,x1,y0,y1,name,sub):
    col,_=MED[name]; d.rounded_rectangle([x0,y0,x1,y1],radius=10,fill=col)
    d.ellipse([x0+14,y0+(y1-y0)/2-16,x0+46,y0+(y1-y0)/2+16],outline='white',width=4)
    d.text((x0+62,y0+(y1-y0)/2-34),name,font=f(28,True),fill='white'); d.text((x0+62,y0+(y1-y0)/2+4),sub,font=f(23),fill='white')
for i,(x0,x1,lgs,title,lines,ch,live,c) in enumerate(cols):
    if live: d.rounded_rectangle([x0,T,x1,B],radius=14,outline=TEAL,width=4)
    else: dashed_rect([x0,T,x1,B],PLUM)
    cx=(x0+x1)/2; n=len(lgs)
    if i>=2:
        w=(x1-x0-60)/2
        for k,(nm,h) in enumerate(lgs): logo(nm,x0+30+w*k+w/2,T+40,w-10,44)
        if i==2:
            medal(x0+20,x1-20,T+84,T+214,'BRONZE',MED['BRONZE'][1])
            d.polygon([(cx-12,T+222),(cx+12,T+222),(cx,T+240)],fill=SLATE)
            medal(x0+20,x1-20,T+248,T+378,'SILVER',MED['SILVER'][1])
        else:
            col=MED['GOLD'][0]; d.rounded_rectangle([x0+20,T+84,x1-20,T+378],radius=10,fill=col)
            d.ellipse([x0+34,T+106,x0+70,T+142],outline='white',width=4); d.text((x0+82,T+106),'GOLD',font=f(28,True),fill='white')
            for k,l in enumerate(['marts:','headways','delay by stop','ghost trips']): d.text((x0+40,T+160+k*52),('· '+l) if k else l,font=f(26,k==0),fill='white')
        ctext({2:'Phase 1, live',3:'Phase 2, nightly'}[i],cx,B-98,f(24,True),PLUM); chip(ch,cx,B-52,c); continue
    for k,(nm,h) in enumerate(lgs):
        logo(nm,cx,T+60+k*92 if n>1 else T+100,(x1-x0)-60,h*1.0 if n>1 else 120)
    ty=T+214
    ctext(title,cx,ty,f(34,True),INK)
    for k,l in enumerate(lines): ctext(l,cx,ty+50+k*36,f(24),BODY)
    ctext('Phase 0, live' if i==0 else 'Phase 1, live',cx,B-98,f(24,True),c); chip(ch,cx,B-54,c)
for a,b in [(560,620),(860,920),(1210,1270)]: arrow(a+4,MID,b-2)
# products
px0,px1=1590,1826
for i,(h,sub) in enumerate([('Reliability','dashboard'),('Ghost bus and','bunching radar'),('Ask the','network (AI)')]):
    y=T+i*175; d.rounded_rectangle([px0,y,px1,y+160],radius=12,outline=TEAL,width=3)
    d.text((px0+22,y+40),h,font=f(28,True),fill=INK); d.text((px0+22,y+84),sub,font=f(28,True),fill=INK)
    arrow(1534,MID,px0-4) if i==1 else None
# category headers
for cx,ic,lab in [(125,'public','DATA SOURCES'),(430,'sync','INGEST'),(740,'stream','STREAM'),(1065,'storage','STORAGE'),(1400,'hub','TRANSFORM'),(1708,'analytics','ANALYSIS')]:
    w=d.textlength(lab,font=f(22,True))+44; x=cx-w/2
    paste(im,ic,INK,32,x,24); d.text((x+42,28),lab,font=f(22,True),fill=INK)
# bands: orchestration, quality, replay
def band(y,ic,c,title,text,taps,live=False,bx=300):
    if live: d.rounded_rectangle([bx,y,1826,y+100],radius=12,outline=c,width=3)
    else: dashed_rect([bx,y,1826,y+100],c)
    d.rounded_rectangle([bx+18,y+24,bx+70,y+76],radius=10,fill=c); paste(im,ic,'white',38,bx+25,y+31)
    d.text((bx+88,y+12),title,font=f(29,True),fill=INK); d.text((bx+88,y+54),text,font=f(26),fill=BODY)
    for tx in taps:
        for yy in range(B+6,y,16): d.line([(tx,yy),(tx,min(yy+8,y))],fill=c,width=3)
band(642,'schedule',PLUM,'Orchestration (live)','Cron on the host: nightly dbt build, raw offload and prune; GitHub Actions deploys the site.',[740,1065,1400],True,bx=620)
band(774,'query_stats',TEAL,'Quality and monitoring (live)','Daily SLA check and live push alerts; every build\'s dbt tests on a public quality page.',[430],True)
band(906,'history',TEAL,'Replay and recovery (live)','Raw protobuf kept, about 4.9 GB a day gzipped; a parser fix rebuilds silver and gold.',[],True)
im.save(A+'project/architecture-wide.png')
