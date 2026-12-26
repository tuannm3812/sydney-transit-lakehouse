"""Stack cards: one card per layer with the official logo, choice, rejected alternative and the reason."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; TEAL='#2E6B66'; PLUM='#825578'; MUTE='#9AA3AD'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
W,H=1806,1000; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
def logo(name,cx,cy,mw,mh):
    lg=Image.open(A+'logos/'+name+'.png').convert('RGBA'); lg=lg.crop(lg.getbbox())
    s=min(mw/lg.width,mh/lg.height); lg=lg.resize((int(lg.width*s),int(lg.height*s)),Image.LANCZOS)
    im.paste(lg,(int(cx-lg.width/2),int(cy-lg.height/2)),lg)
cards=[
 ('INGEST · LIVE',TEAL,[('python',70),('aws',56)],'Python collector on EC2','live since 17 Nov','One always-on process, 2 GB'),
 ('BENCHMARK LOG',PLUM,[('redpanda',84)],'Redpanda, on demand','over Kafka or Kinesis','Kafka API in 1 GB, no ZooKeeper'),
 ('PROCESSING',PLUM,[('python',62),('spark',70)],'Light worker; Spark benchmark','over Flink','Worker fits 2 GB; Spark compared'),
 ('TABLE FORMAT',PLUM,[('iceberg',60)],'Iceberg on object storage','over Delta Lake or Hudi','Engine-neutral, time travel'),
 ('TRANSFORM',PLUM,[('dbt',56)],'dbt models and tests','gold marts behind tests','Tests and docs come free'),
 ('SERVE',PLUM,[('duckdb',52)],'DuckDB now, Trino later','queries the gold marts','Fast, free, reads Iceberg'),
]
CW,CH,GX,GY=580,442,30,30; TOPY=56
CON=['Single process, no failover yet','Single node, no replication','Spark needs 8 to 16 GB to run','Small files need compaction','Batch runs, not streaming','One machine; Trino to scale']
YES=Image.open(A+'icons/status-yes.png').convert('RGBA').resize((30,30),Image.LANCZOS); NO=Image.open(A+'icons/status-no.png').convert('RGBA').resize((30,30),Image.LANCZOS)
PH=['Phase 0, live','Benchmark, 7 Dec','Phase 1, live','Phase 1, live','Phase 2, nightly','Phase 2, live']
LIVE=[True,False,True,True,True,True]
SK=[('Python','Docker'),('Streaming',),('Streaming',),('Lakehouse',),('Incremental','Quality'),('Analytics',)]
# key row
kx=3; KF=f(24)
d.rounded_rectangle([kx,8,kx+30,38],radius=6,fill='#F6F7F9',outline=TEAL,width=4); d.text((kx+42,9),'Running today',font=KF,fill=BODY); kx+=42+d.textlength('Running today',font=KF)+40
d.rounded_rectangle([kx,8,kx+30,38],radius=6,fill='#F6F7F9',outline=HAIR,width=2); d.text((kx+42,9),'On demand',font=KF,fill=BODY); kx+=42+d.textlength('On demand',font=KF)+40
t='over Flink'; d.text((kx,9),t,font=KF,fill=MUTE); w0=d.textlength('over ',font=KF); w=d.textlength(t,font=KF); d.line([(kx+w0,24),(kx+w,24)],fill=MUTE,width=2)
d.text((kx+w+12,9),'Alternative considered, struck through',font=KF,fill=BODY); kx+=w+12+d.textlength('Alternative considered, struck through',font=KF)+40
d.rounded_rectangle([kx,6,kx+86,40],radius=17,fill='white',outline=PLUM,width=2); d.text((kx+16,10),'Skill',font=f(22,True),fill=PLUM); d.text((kx+100,9),'Skill it shows',font=KF,fill=BODY); kx+=100+d.textlength('Skill it shows',font=KF)+40
im.paste(YES,(int(kx),8),YES); d.text((kx+40,9),'Strength',font=KF,fill=BODY); kx+=40+d.textlength('Strength',font=KF)+36
im.paste(NO,(int(kx),8),NO); d.text((kx+40,9),'Limit',font=KF,fill=BODY)
for i,(lab,c,lgs,choice,alt,why) in enumerate(cards):
    x=3+(i%3)*(CW+GX); y=TOPY+(i//3)*(CH+GY)
    d.rounded_rectangle([x,y,x+CW,y+CH],radius=14,fill='#F6F7F9',outline=TEAL if LIVE[i] else HAIR,width=4 if LIVE[i] else 2)
    d.rectangle([x,y+14,x+8,y+CH-14],fill=c)
    d.text((x+32,y+26),lab,font=f(24,True),fill=c)
    if len(lgs)==2:
        logo(lgs[0][0],x+CW-160,y+72,150,lgs[0][1]*1.1); logo(lgs[1][0],x+CW-62,y+72,96,lgs[1][1]*1.1)
    else: logo(lgs[0][0],x+CW-125,y+76,175,lgs[0][1]*1.15)
    d.text((x+32,y+140),choice,font=f(36,True),fill=INK)
    w=d.textlength(alt,font=f(28)); d.text((x+32,y+196),alt,font=f(28),fill=MUTE)
    if alt.startswith('over '): d.line([(x+32+d.textlength('over ',font=f(28)),y+213),(x+32+w,y+213)],fill=MUTE,width=2)
    d.line([(x+32,y+258),(x+CW-32,y+258)],fill=HAIR,width=2)
    im.paste(YES,(x+32,y+272),YES); d.text((x+74,y+270),why,font=f(27),fill=INK)
    im.paste(NO,(x+32,y+316),NO); d.text((x+74,y+314),CON[i],font=f(27),fill=BODY)
    d.line([(x+32,y+362),(x+CW-32,y+362)],fill=HAIR,width=2)
    pc=TEAL if LIVE[i] else PLUM; pt=PH[i]; pw=d.textlength(pt,font=f(23,True))+30
    d.rounded_rectangle([x+32,y+380,x+32+pw,y+422],radius=21,fill=pc); d.text((x+47,y+387),pt,font=f(23,True),fill='white')
    sx=x+CW-32
    for sk in reversed(SK[i]):
        sw=d.textlength(sk,font=f(23,True))+30; sx-=sw
        d.rounded_rectangle([sx,y+380,sx+sw,y+422],radius=21,fill='white',outline=pc,width=2); d.text((sx+15,y+387),sk,font=f(23,True),fill=pc); sx-=10
im.save(A+'project/stack-cards.png'); print(W,H)
