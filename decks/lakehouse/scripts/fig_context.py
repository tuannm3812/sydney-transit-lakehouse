"""Audience icons (slide 8) and the skills-by-phase map (slide 9), palette A."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
C={'slate':'#526174','blue':'#32658A','plum':'#825578','ochre':'#896521','teal':'#2E6B66'}
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
def icon(name,col,draw):
    im=Image.new('RGBA',(264,264),(0,0,0,0)); d=ImageDraw.Draw(im); draw(d,col); im.save(A+f'project/icon-{name}.png')
def rider(d,c):  # person at a stop sign
    d.ellipse([70,30,130,90],fill=c); d.rounded_rectangle([55,100,145,230],radius=30,fill=c)
    d.rectangle([185,40,197,240],fill=c); d.rounded_rectangle([160,30,222,90],radius=12,fill=c)
def planner(d,c):  # route with stops
    d.line([(30,200),(100,120),(160,160),(234,60)],fill=c,width=18,joint='curve')
    for x,y in [(30,200),(100,120),(160,160),(234,60)]: d.ellipse([x-22,y-22,x+22,y+22],fill='white',outline=c,width=12)
def press(d,c):  # megaphone
    d.polygon([(40,100),(150,40),(150,224),(40,164)],fill=c); d.rectangle([20,100,50,164],fill=c)
    d.arc([150,80,240,184],-60,60,fill=c,width=16); d.rectangle([60,164,95,236],fill=c)
def hiring(d,c):  # briefcase
    d.rounded_rectangle([20,80,244,220],radius=22,fill=c); d.rounded_rectangle([90,40,174,92],radius=14,outline=c,width=16)
    d.rectangle([20,140,244,152],fill='white')
icon('rider',C['blue'],rider); icon('planner',C['plum'],planner); icon('press',C['ochre'],press); icon('hiring',C['teal'],hiring)

# Skills by phase: each row a skill, dots where a phase proves it, evidence beside
W,H=2400,900; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
phases=['Phase 0\nCollect','Phase 1\nStream','Phase 2\nMarts','Phase 3\nProduct','Phase 4\nAnalyst']
rows=[('Streaming','blue','Polled API → light worker; Redpanda + Spark benchmark',[1]),
      ('Incremental loads','plum','Iceberg merge and dedupe, incremental dbt, replay from bronze',[1,2]),
      ('Data quality and cost','ochre','Capture and freshness SLAs, a written cost model',[0,1,2]),
      ('Applied AI','teal','Text-to-SQL analyst over gold marts, with an evaluation set',[4])]
X0=1150; CW=250; Y0=170; RH=180
for j,p in enumerate(phases):
    cx=X0+j*CW+CW/2
    for k,line in enumerate(p.split('\n')):
        tb=d.textbbox((0,0),line,font=f(40,k==0)); d.text((cx-(tb[2]-tb[0])/2,30+k*50),line,font=f(40,k==0),fill=INK if k==0 else BODY)
for i,(name,acc,ev,ph) in enumerate(rows):
    y=Y0+i*RH; d.rectangle([0,y,W,y+RH-14],fill='#F7F8F9')
    d.rectangle([0,y,14,y+RH-14],fill=C[acc])
    d.text((44,y+30),name,font=f(48,True),fill=INK); d.text((44,y+96),ev,font=f(36),fill=BODY)
    d.line([(X0+CW/2,y+RH/2-7),(X0+4*CW+CW/2,y+RH/2-7)],fill=HAIR,width=6)
    for j in range(5):
        cx=X0+j*CW+CW/2; cy=y+RH/2-7
        if j in ph: d.ellipse([cx-34,cy-34,cx+34,cy+34],fill=C[acc])
        else: d.ellipse([cx-14,cy-14,cx+14,cy+14],fill='white',outline=HAIR,width=6)
im.save(A+'project/skills-map.png')
