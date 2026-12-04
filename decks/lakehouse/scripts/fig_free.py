"""Free credits, trials and free tiers per tool, and how the project would use each (slide free-offers).
Official pages read 25 Nov 2026: AWS free plan (aws.amazon.com whats-new 2025/07): USD 100 at sign-up + up to USD 100 more for using
services such as EC2 and Bedrock, plan ends 6 months after sign-up or when credits run out. Databricks Free Edition limits page
(updated 16 Nov 2026): no cost, serverless only, one 2X-Small SQL warehouse, daily quota shut-off, no commercial use; AWS Marketplace
listing prodview-wtyi5lgtce6n6: 14-day trial, up to USD 400 credit. Snowflake trial accounts doc: 30 days or until the free balance
is used, no payment details needed. BigQuery sandbox doc (10 Nov 2026): no card, 10 GiB storage, 1 TiB queries a month, tables expire
after 60 days; Google Cloud free page (13 Nov 2026): USD 300 for 90 days needs a card; always-free 1 TiB queries and 10 GiB a month."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; V=['#3B528B','#21918C','#5EC962']
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
def wrap(d,text,font,width):
    out=[]; line=''
    for w in text.split():
        t=(line+' '+w).strip()
        if d.textlength(t,font=font)<=width: line=t
        else: out.append(line); line=w
    return out+[line]
def logo(im,name,cx,cy,bw,bh):
    lg=Image.open(A+'logos/'+name+'.png').convert('RGBA'); r=min(bw/lg.width,bh/lg.height)
    lg=lg.resize((int(lg.width*r),int(lg.height*r)),Image.LANCZOS); im.paste(lg,(int(cx-lg.width/2),int(cy-lg.height/2)),lg)
W,H=2400,924; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
YES=Image.open(A+'icons/status-yes.png').convert('RGBA').resize((34,34),Image.LANCZOS); NO=Image.open(A+'icons/status-no.png').convert('RGBA').resize((34,34),Image.LANCZOS)
X0=[0,560,1250,1860]
for x,c in zip(X0,['Tool','What is free','The catch','How we would use it']): d.text((x+(24 if x==0 else 0),0),c.upper(),font=f(28,True),fill=BODY)
ROWS=[('aws','AWS','Our host now',True,['USD 100 credit at sign-up','Up to USD 100 more for trying services'],['Plan ends 6 months after sign-up','Only free-tier instance types'],'Claim the extra USD 100: hosting paid to about mid-May, not early March'),
 ('databricks-mark','Databricks','Free Edition and trial',False,['Free Edition at no cost','14-day trial, up to USD 400 credit'],['Free Edition: no commercial use','Daily compute quota'],'Run the one-day Spark benchmark on the trial'),
 ('snowflake-mark','Snowflake','30-day trial',False,['30 days of trial credit','No card needed to sign up'],['Clock starts at sign-up','AI features need a card'],'One week reading our Iceberg tables, once backfilled'),
 ('bigquery-mark','BigQuery','Sandbox and free tier',False,['1 TiB of queries a month','10 GiB storage, no card'],['Sandbox tables expire after 60 days','USD 300 trial needs a card'],'Load a gold mart sample and compare SQL, free'),
 ('duckdb-mark','Open source','Rest of our stack',True,['DuckDB, dbt Core, Iceberg, Spark','Redpanda and Evidence'],['We run and upgrade them','Only the host costs money'],'Keep using them: zero licence cost')]
G=12; top=48; RH=(H-top-G*(len(ROWS)-1)-4)/len(ROWS); y=top; LH=44; BF=f(30)
for lg,n,sub,ours,ok,no,use in ROWS:
    c=V[0] if ours else V[1]
    d.rounded_rectangle([0,y,W-4,y+RH],radius=14,fill='#EEF1F7' if ours else 'white',outline=HAIR,width=3); d.rectangle([0,y+10,8,y+RH-10],fill=c)
    logo(im,lg,90,y+RH/2,120,84)
    d.text((176,y+RH/2-46),n,font=f(38,True),fill=INK); d.text((176,y+RH/2+4),sub,font=f(30,True),fill=c)
    for k,(items,ic) in enumerate([(ok,YES),(no,NO)]):
        x=X0[k+1]; ty=y+(RH-len(items)*LH)/2
        for j,t in enumerate(items):
            im.paste(ic,(int(x),int(ty+j*LH+3)),ic); d.text((x+48,ty+j*LH),t,font=BF,fill=INK)
            assert d.textlength(t,font=BF)<=X0[k+2]-x-70, t
    ls=wrap(d,use,f(30,True),W-X0[3]-34); assert len(ls)<=3, use; ty=y+(RH-len(ls)*40)/2
    for j,l in enumerate(ls): d.text((X0[3],ty+j*40),l,font=f(30,True),fill=c)
    y+=RH+G
im.save(A+'project/free-offers.png'); print('free',W,H)
