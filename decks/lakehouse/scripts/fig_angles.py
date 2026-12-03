"""Angle map: eight product angles placed by effort (plan) and archive needed (our reading); MVP filled, stretch outlined."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; TEAL='#2E6B66'; PALE='#E8F2F0'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
W,H=2400,1011; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
# legend on top
d.rounded_rectangle([0,6,56,40],radius=17,fill=TEAL); d.text((68,6),'MVP, first release',font=f(28),fill=BODY)
lx=68+d.textlength('MVP, first release',font=f(28))+44
d.rounded_rectangle([lx,6,lx+56,40],radius=17,fill='white',outline=TEAL,width=4); d.text((lx+68,6),'Stretch, waits for archive or new sources',font=f(28),fill=BODY)
L,R,T,B=250,W-4,64,920
cols=['Works on live data','Needs days of archive','Needs weeks of archive']
rows=['High effort','Medium effort','Low effort']
cw=(R-L)/3; rh=(B-T)/3
for i,c in enumerate(cols):
    d.rectangle([L+i*cw+5,T,L+(i+1)*cw-5,B],fill='#F4F5F6')
    w=d.textlength(c,font=f(34,True)); d.text((L+i*cw+(cw-w)/2,B+26),c,font=f(34,True),fill=INK)
for k in range(3):   # archive arrow under the axis labels
    pass

for j,r in enumerate(rows):
    w1,w2=r.split(' ')
    d.text((0,T+j*rh+rh/2-40),w1,font=f(34,True),fill=INK); d.text((0,T+j*rh+rh/2+4),w2,font=f(30),fill=BODY)
    if j: d.line([(L,T+j*rh),(R,T+j*rh)],fill='white',width=10)
def card(c,r,k,n,title,sub,mvp,of=1):
    cx0=L+c*cw+26; cx1=L+(c+1)*cw-26; ch=110
    cy=T+r*rh+(rh-ch*of-18*(of-1))/2+k*(ch+18)
    d.rounded_rectangle([cx0,cy,cx1,cy+ch],radius=18,fill=TEAL if mvp else 'white',outline=TEAL,width=4)
    d.ellipse([cx0+18,cy+27,cx0+74,cy+83],fill='white' if mvp else TEAL)
    t=str(n); w=d.textlength(t,font=f(36,True)); d.text((cx0+46-w/2,cy+32),t,font=f(36,True),fill=TEAL if mvp else 'white')
    d.text((cx0+94,cy+14),title,font=f(34,True),fill='white' if mvp else INK)
    d.text((cx0+94,cy+60),sub,font=f(27),fill='#E3EEEC' if mvp else BODY)
card(0,1,0,2,'Bunching radar','buses closer than the headway',True)
card(1,1,0,1,'Ghost buses','scheduled trips that never run',True,2)
card(1,1,1,4,'Ask the network','text-to-SQL over the gold marts',True,2)
card(1,2,0,8,'Replay and time travel','any past hour from Iceberg',True,2)
card(1,2,1,7,'Daily network brief','grounded numbers, gold marts',False,2)
card(2,1,0,5,'Weather and events lens','needs BoM and hazard feeds',False)
card(2,0,0,3,'Delay contagion map','graph model over weeks',False,2)
card(2,0,1,6,'Missed connection predictor','streaming features, inference',False,2)
im.save(A+'project/angle-map.png'); print(W,H)
