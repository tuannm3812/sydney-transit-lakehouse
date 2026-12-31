"""Appendix contents as a compact index: groups run down three columns in order, one line per slide with its page number.
Room for about 32 lines, so new appendix slides only need a row in G. The picture holds the headings and rules; the rows go to
appendix-toc.json, and project_layouts.py sets them as text that links to each slide."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys, json; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
S=json.load(open(ROOT+'/brief-content.json'))['slides']; IDS={x['id'] for x in S}
G=[('Data and method','stream','#32658A',[('live-data','What the live feeds are'),('quota','Twelve feeds inside the daily quota'),('worked','One poll through three layers'),('data-dictionary','Data dictionary')]),
   ('Design as built','layers','#825578',[('arch-full','The full lakehouse'),('layer-bronze','Bronze layer in detail'),('layer-silver','Silver layer in detail'),('layer-gold','Gold layer in detail'),('stack','Why these tools')]),
   ('Checks and ideas','query_stats','#2E6B66',[('example-ghost','Route 292: a ghost day set aside'),('angles','Eight product angles')]),
   ('Plan, cost and decisions','analytics','#896521',[('phases','Five phases and their gates'),('proves','Milestones and skills'),('platforms-cost','Paid platforms: estimated cost'),('decisions','Decisions so far')]),
   ('Sources','menu_book','#5A6370',[('glossary','Glossary'),('references','Sources'),('references-storm','Sources: storm, prior work, prices'),('credits','Image credits')])]
assert all(i in IDS for g in G for i,_ in g[3])   # every row names a real slide
W,H=2400,924; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
COLS=3; gap=60; cw=(W-gap*(COLS-1))/COLS; HEAD=84; ROW=72; SEP=40
cols=[[] for _ in range(COLS)]; hts=[0]*COLS
k=0
for g in G:   # groups run down a column in order and move to the next column when the page is full
    h=HEAD+ROW*len(g[3])+SEP
    if hts[k]+h-SEP>H and hts[k]>0 and k<COLS-1: k+=1
    cols[k].append(g); hts[k]+=h
rows=[]
for ci,col in enumerate(cols):
    x=ci*(cw+gap); y=0
    for name,ic,c,items in col:
        d.rounded_rectangle([x,y,x+cw,y+60],radius=12,fill=c); paste(im,ic,'white',40,x+16,y+10); d.text((x+70,y+11),name,font=f(34,True),fill='white')
        y+=HEAD
        for sid,label in items:
            rows.append(dict(slide=sid,label=label,x=round(x),y=y,color=c))
            d.line([(x,y+ROW-4),(x+cw,y+ROW-4)],fill=HAIR,width=2); y+=ROW
        y+=SEP
im.save(A+'project/appendix-toc.png')
json.dump(dict(width=W,height=H,rows=rows),open(A+'project/appendix-toc.json','w'),indent=1); print(W,H,hts)
