"""Cost: the AWS bill to 13 Dec (USD 37.58 before credits), how long the USD 82.42 of credits left lasts, and the host after the credits.
Source: docs/reports/final-report-20261214.md section 3.7 (R4-01, AWS Billing read 13 Dec 2026); host prices docs/15_phase4.md section 7 (27 Dec 2026)."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; RED='#B23A2E'
PLUM='#825578'; BLUE='#32658A'; SLATE='#526174'; TEAL='#2E6B66'; OCHRE='#896521'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
W,H=1800,840; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
PW=560
def logo(path,x,y,h,right=False):
    L=Image.open(A+path).convert('RGBA'); L=L.crop(L.getbbox()); w=int(L.width*h/L.height); L=L.resize((w,int(h)),Image.LANCZOS)
    im.paste(L,(int(x-w if right else x),int(y)),L); return w
def panel(x,title):
    d.text((x,4),title,font=f(33,True),fill=INK); d.line([(x,60),(x+PW,60)],fill=HAIR,width=3)
def para(x,y,lines,fs=34,c=BODY,gap=54):
    for k,l in enumerate(lines): d.text((x,y+k*gap),l,font=f(fs),fill=c)
# 1 the bill so far (AWS Billing, read 13 Dec; R4-01 section 3.7)
x=0; panel(x,'Where USD 37.58 went, to 13 Dec')
bx0,bx1=x,x+PW; tot=37.58; ys=136
parts=[('EC2 instances',24.87,'#3B528B'),('EC2 other',8.00,'#21918C'),('VPC',3.43,'#5EC962'),('S3',1.28,'#FDE725')]
cx=bx0
for nm,v,c in parts:
    w=(bx1-bx0)*v/tot; d.rectangle([cx,ys,cx+w-4,ys+190],fill=c); cx+=w
d.text((bx0+22,ys+40),'EC2 instances',font=f(36,True),fill='white'); d.text((bx0+22,ys+98),'USD 24.87',font=f(31),fill='white')
logo('logos/aws.png',bx1,72,40,right=True)
c1,c2,c3=bx0,bx0+200,bx0+390
d.text((c1,ys+220),'EC2 other',font=f(32,True),fill='#21918C'); d.text((c1,ys+258),'USD 8.00',font=f(31),fill=BODY); d.text((c1,ys+296),'mostly disk',font=f(26),fill=BODY)
d.text((c2,ys+220),'VPC',font=f(32,True),fill='#3E8E33'); d.text((c2,ys+258),'USD 3.43',font=f(31),fill=BODY); d.text((c2,ys+296),'public IPv4',font=f(26),fill=BODY)
d.text((c3,ys+220),'S3',font=f(32,True),fill='#8A7A00'); d.text((c3,ys+258),'USD 1.28',font=f(31),fill=BODY); d.text((c3,ys+296),'raw and extract',font=f(26),fill=BODY)
d.line([(x,ys+360),(x+PW,ys+360)],fill=HAIR,width=2)
para(x,ys+386,['November USD 14.86, December to','13 Dec USD 22.72, before credits.','December includes the Spark','benchmark host, 3 to 9 Dec.'])
# 2 runway of the credits left
x=620; panel(x,'How long the USD 82.42 left lasts')
ys=136; mx0,mx1=x,x+PW; days=90  # axis: 13 Dec + 0..90 days
for i,(lab,sub,dd,c) in enumerate([('to about 25 Jan','at December\'s rate',43,'#440154'),('to about 1 Mar','at November\'s rate',78,'#3B528B')]):
    y=ys+i*100; w=(mx1-mx0)*dd/days; d.rectangle([mx0,y,mx0+w,y+86],fill=c)
    d.text((mx0+18,y+8),lab,font=f(32,True),fill='white'); d.text((mx0+18,y+48),sub,font=f(26),fill='white')
ya=ys+215; d.line([(mx0,ya),(mx1,ya)],fill=HAIR,width=3)
for m,lab in [(0,'13 Dec'),(50,'1 Feb'),(78,'1 Mar')]:
    xx=mx0+(mx1-mx0)*m/days; d.line([(xx,ya),(xx,ya+16)],fill=HAIR,width=3); w=d.textlength(lab,font=f(28)); d.text((min(max(xx-w/2,mx0),mx1-w),ya+22),lab,font=f(28),fill=BODY)
d.line([(x,ys+340),(x+PW,ys+340)],fill=HAIR,width=2)
para(x,ys+372,['Credits run out late January to','early March 2027; the free-plan','account then closes unless it is','upgraded to a paid plan.'])
# 3 after the credits
x=1240; panel(x,'After the credits, always-on host')
ys=136
for i,(nm,val,c,sub) in enumerate([('AWS, paid plan','about AUD 54 / month',RED,'USD 35; over the AUD 30 budget'),('Hetzner VM','AUD 26 to 40 / month',OCHRE,'AUD 26 plan may not be orderable')]):
    y=ys+i*215; d.rounded_rectangle([x,y,x+PW,y+195],radius=14,fill='#F6F7F9'); d.rectangle([x,y+12,x+10,y+183],fill=c)
    d.text((x+36,y+24),nm,font=f(32,True),fill=INK); logo({'AWS, paid plan':'logos/aws.png','Hetzner VM':'logos/hetzner.png'}[nm],x+PW-28,y+28,{'AWS, paid plan':44,'Hetzner VM':26}[nm],right=True); d.text((x+36,y+72),val,font=f(38,True),fill=c); d.text((x+36,y+134),sub,font=f(30),fill=BODY)
d.line([(x,ys+440),(x+PW,ys+440)],fill=HAIR,width=2)
para(x,ys+472,['Prices checked 27 Dec 2026.','Decide by mid-January 2027.'])
im.save(A+'project/cost-runway.png'); print(W,H)
