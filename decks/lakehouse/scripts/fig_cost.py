"""Cost: where the USD 28 a month goes, how long the credit lasts, and the Phase 1 host choice (taller, larger type)."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; RED='#B23A2E'
PLUM='#825578'; BLUE='#32658A'; SLATE='#526174'; TEAL='#2E6B66'; OCHRE='#896521'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
W,H=1800,816; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
PW=560
def logo(path,x,y,h,right=False):
    L=Image.open(A+path).convert('RGBA'); L=L.crop(L.getbbox()); w=int(L.width*h/L.height); L=L.resize((w,int(h)),Image.LANCZOS)
    im.paste(L,(int(x-w if right else x),int(y)),L); return w
def panel(x,title):
    d.text((x,4),title,font=f(33,True),fill=INK); d.line([(x,60),(x+PW,60)],fill=HAIR,width=3)
def para(x,y,lines,fs=34,c=BODY,gap=54):
    for k,l in enumerate(lines): d.text((x,y+k*gap),l,font=f(fs),fill=c)
# 1 monthly split
x=0; panel(x,'Where USD 28 a month goes')
bx0,bx1=x,x+PW; tot=33; ys=120; cut=bx0+(bx1-bx0)*23/tot; cut2=bx0+(bx1-bx0)*28/tot
d.rectangle([bx0,ys,cut,ys+190],fill='#3B528B'); d.rectangle([cut+4,ys,cut2,ys+190],fill='#21918C')
d.rectangle([cut2+4,ys,bx1,ys+190],fill='white',outline='#5EC962',width=4)
for k in range(int(cut2)+4,int(bx1),16): d.line([(k,ys+4),(min(k+12,bx1-3),ys+186)],fill='#BFE8B5',width=3)
d.text((bx0+22,ys+40),'EC2 t3.small',font=f(36,True),fill='white'); d.text((bx0+22,ys+98),'USD 23, incl IPv4',font=f(31),fill='white')
c1,c2,c3=bx0,bx0+200,bx0+390
d.text((c1,ys+220),'TfNSW API',font=f(32,True),fill=TEAL); d.text((c1,ys+258),'USD 0',font=f(31),fill=BODY); logo('project/tfnsw/tfnsw-logo.png',c1,ys+300,46); logo('logos/aws.png',bx1,72,40,right=True)
d.text((c2,ys+220),'80 GB disk',font=f(32,True),fill='#21918C'); d.text((c2,ys+258),'USD 5',font=f(31),fill=BODY)
d.text((c3,ys+220),'S3 raw',font=f(32,True),fill='#3E8E33'); d.text((c3,ys+258),'~USD 5 by Feb',font=f(31),fill=BODY); d.text((c3,ys+296),'estimate',font=f(26),fill=BODY)
d.line([(x,ys+360),(x+PW,ys+360)],fill=HAIR,width=2)
para(x,ys+386,['USD 28 now; S3 grows as raw piles up,','to about USD 5 a month by February.','The disk now keeps 3 days, so 80 GB','is enough with room to spare.'])
# 2 runway
x=620; panel(x,'How long the USD 100 credit lasts')
ys=120; mx0,mx1=x,x+PW
run=mx0+(mx1-mx0)*3.5/4
d.rectangle([mx0,ys,run,ys+190],fill='#440154'); d.text((mx0+22,ys+40),'about 3.5 months',font=f(38,True),fill='white'); d.text((mx0+22,ys+98),'at USD 28 a month',font=f(31),fill='white')
d.line([(run,ys-10),(run,ys+215)],fill=RED,width=6)
ya=ys+215; d.line([(mx0,ya),(mx1,ya)],fill=HAIR,width=3)
for m in range(5):
    xx=mx0+(mx1-mx0)*m/4; d.line([(xx,ya),(xx,ya+16)],fill=HAIR,width=3); t=str(m); w=d.textlength(t,font=f(28)); d.text((min(max(xx-w/2,mx0),mx1-w),ya+22),t,font=f(28),fill=BODY)
d.text((mx0,ya+62),'months from 17 Nov',font=f(28),fill=BODY)
d.line([(x,ys+340),(x+PW,ys+340)],fill=HAIR,width=2)
para(x,ys+372,['Credits start 17 Nov and run out','in early March 2027; after that,','hosting is paid out of pocket.'])
# 3 phase 1 host
x=1240; panel(x,'Spark benchmark host, 8 to 16 GB')
ys=120
for i,(nm,val,c,sub) in enumerate([('AWS EC2','USD 50+ / month',RED,'over the AUD 30 budget'),('Hetzner VM','about AUD 21 / month',TEAL,'inside the AUD 30 budget')]):
    y=ys+i*215; d.rounded_rectangle([x,y,x+PW,y+195],radius=14,fill='#F6F7F9'); d.rectangle([x,y+12,x+10,y+183],fill=c)
    d.text((x+36,y+24),nm,font=f(32,True),fill=INK); logo({'AWS EC2':'logos/aws.png','Hetzner VM':'logos/hetzner.png'}[nm],x+PW-28,y+28,{'AWS EC2':44,'Hetzner VM':26}[nm],right=True); d.text((x+36,y+72),val,font=f(38,True),fill=c); d.text((x+36,y+134),sub,font=f(30),fill=BODY)
d.line([(x,ys+440),(x+PW,ys+440)],fill=HAIR,width=2)
para(x,ys+472,['Choose before the credits end;','Hetzner is the fallback.'])
im.save(A+'project/cost-runway.png'); print(W,H)
