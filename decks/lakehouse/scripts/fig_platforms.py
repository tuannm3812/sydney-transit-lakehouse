"""Paid platforms vs the budget stack: (a) estimated monthly cost ranges at our volume, (b) strengths, weaknesses and fit.
Estimates only, list prices read 24 Nov 2026 (see notes on the slides and claims-register.md):
Snowflake pricing guide (AWS Sydney Standard USD 2.75/credit, XS = 1 credit/h, 60 s minimum, storage USD 25/TB-month);
BigQuery pricing page (USD 6.25/TiB on-demand, first 1 TiB/month free, batch loads free, storage ~USD 0.023/GiB-month, 10 GiB free);
Athena USD 5/TB scanned (pricing page example); Glue USD 0.44/DPU-hour, Spark min 2 DPU, 1-minute minimum;
Databricks AWS Premium list (secondary sources, Oct 2026): Jobs serverless USD 0.35/DBU, SQL serverless USD 0.70/DBU, 2X-Small 4 DBU/h."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; SOFT='#F4F5F6'; TEAL='#2E6B66'; OCHRE='#896521'; RED='#B23A2E'
V=['#3B528B','#21918C','#5EC962']
LOGO={'Budget stack':'duckdb-mark','AWS-native':'aws','BigQuery':'bigquery-mark','Snowflake':'snowflake-mark','Databricks':'databricks-mark'}
def logo(im,key,cx,cy,bw,bh):
    lg=Image.open(A+'logos/'+LOGO[key]+'.png').convert('RGBA'); r=min(bw/lg.width,bh/lg.height)
    lg=lg.resize((int(lg.width*r),int(lg.height*r)),Image.LANCZOS); im.paste(lg,(int(cx-lg.width/2),int(cy-lg.height/2)),lg)
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
def wrap(d,text,font,width):
    out=[]; line=''
    for w in text.split():
        t=(line+' '+w).strip()
        if d.textlength(t,font=font)<=width: line=t
        else: out.append(line); line=w
    return out+[line]
P=[('Budget stack (ours)','VM, Iceberg on S3, DuckDB, dbt',33,33,True),
   ('AWS-native','Athena SQL, Glue jobs, same Iceberg on S3',35,60,False),
   ('BigQuery','Google warehouse; raw crosses from AWS',35,55,False),
   ('Snowflake','Standard edition, AWS Sydney',120,200,False),
   ('Databricks','Serverless jobs and SQL, Premium',120,250,False)]
# ---- (a) cost ranges
W,H=1300,760; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
kx=0
for c,t in [(V[0],'Our stack'),(V[1],'Paid option, estimated range')]:
    d.rounded_rectangle([kx,8,kx+40,36],radius=6,fill=c); kx+=52; d.text((kx,2),t,font=f(32),fill=BODY); kx+=d.textlength(t,font=f(32))+44
L=390; R=W-20; mx=260; X=lambda v:L+(R-L)*v/mx; top=76; rh=108
for t in range(0,261,50):
    d.line([(X(t),top-6),(X(t),top+len(P)*rh)],fill='#E6E9EC',width=2); d.text((X(t),top+len(P)*rh+10),f'{t}',font=f(30),fill=BODY,anchor='ma')
for i,(n,sub,lo,hi,ours) in enumerate(P):
    y=top+i*rh+28; c=V[0] if ours else V[1]
    logo(im,n.replace(' (ours)',''),28,y+24,56,50); d.text((70,y),n.replace(' (ours)',''),font=f(40,True),fill=INK)
    if lo==hi: d.ellipse([X(lo)-22,y+2,X(lo)+22,y+46],fill=c); lab=f'about {lo}'
    else: d.rounded_rectangle([X(lo),y+4,X(hi),y+44],radius=20,fill=c); lab=f'{lo} to {hi}'
    fn=f(38,True); lw=d.textlength(lab,font=fn)
    g=40 if lo==hi else 24
    if X(hi)+g+lw>W-4: d.text((X(lo)-24-lw,y-2),lab,font=fn,fill=c)
    else: d.text((X(hi)+g,y-2),lab,font=fn,fill=c)
y=top+len(P)*rh+58
d.text((0,y),'USD a month, same workload; every total keeps the USD 28 collector VM',font=f(32),fill=BODY)
im.save(A+'project/platform-cost.png'); print('cost',W,H,y)
# ---- (b) strengths, weaknesses, fit: logo per platform, bullets with tick and cross
W,H=2400,924; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
YES=Image.open(A+'icons/status-yes.png').convert('RGBA').resize((34,34),Image.LANCZOS); NO=Image.open(A+'icons/status-no.png').convert('RGBA').resize((34,34),Image.LANCZOS)
X0=[0,560,1280,1960]
for x,c in zip(X0,['Platform','Strengths','Weaknesses at our size','Fits when']): d.text((x+(24 if x==0 else 0),0),c.upper(),font=f(28,True),fill=BODY)
ROWS=[('Budget stack','about USD 33',True,['Open formats, no lock-in','Cheapest by far','Shows the engineering'],['One 2 GB host','We run upgrades and recovery','Single-node limit'],'Now: one person, about 5 GB a day'),
 ('AWS-native','USD 35 to 60',False,['Same S3 and Iceberg tables','Pay per TB scanned','Glue catalog free to 1M objects'],['Glue Spark: 2 DPU, 1 min minimum','Jobs tied to AWS'],'First upgrade if the host gets tight'),
 ('BigQuery','USD 35 to 55',False,['First 1 TiB of queries free a month','Batch loads free','No servers to run'],['Raw has to leave AWS','A second cloud to secure and bill'],'A Google Cloud employer or team'),
 ('Snowflake','USD 120 to 200',False,['Easiest SQL warehouse','Per-second billing','Reads Iceberg on S3'],['60 s minimum per resume','Hourly small loads pay for idle time'],'Many analysts, concurrency, data sharing'),
 ('Databricks','USD 120 to 250',False,['Spark, streaming, notebooks in one','Matches the Spark benchmark'],['Complex DBU pricing','Overkill at about 5 GB a day'],'Streaming at scale, ML, a Spark team')]
G=12; top=48; RH=(H-top-G*(len(ROWS)-1)-4)/len(ROWS); y=top; LH=44; BF=f(31)
for n,cost,ours,ss,ws,fit in ROWS:
    c=V[0] if ours else V[1]
    d.rounded_rectangle([0,y,W-4,y+RH],radius=14,fill='#EEF1F7' if ours else 'white',outline=HAIR,width=3); d.rectangle([0,y+10,8,y+RH-10],fill=c)
    logo(im,n,90,y+RH/2,120,84)
    d.text((176,y+RH/2-46),n,font=f(38,True),fill=INK); d.text((176,y+RH/2+4),cost,font=f(32,True),fill=c)
    for k,(items,ic) in enumerate([(ss,YES),(ws,NO)]):
        x=X0[k+1]; ty=y+(RH-len(items)*LH)/2
        for j,t in enumerate(items):
            im.paste(ic,(int(x),int(ty+j*LH+3)),ic); d.text((x+48,ty+j*LH),t,font=BF,fill=INK)
            assert d.textlength(t,font=BF)<=X0[k+2]-x-70, t
    ls=wrap(d,fit,f(31,True),W-X0[3]-30)[:3]; ty=y+(RH-len(ls)*40)/2
    for j,l in enumerate(ls): d.text((X0[3],ty+j*40),l,font=f(31,True),fill=c)
    y+=RH+G
im.save(A+'project/platform-fit.png'); print('fit',W,H)
