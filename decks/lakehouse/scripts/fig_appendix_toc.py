"""Appendix contents as a compact index: groups run down three columns in order, one line per slide with its page number.
Room for about 40 lines, so new appendix slides only need a row in G. Page numbers are read from the brief."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys, json; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
S=json.load(open(ROOT+'/brief-content.json'))['slides']; N={x['id']:i for i,x in enumerate(S,1)}
G=[('Progress and plans','analytics','#896521',[('progress','Phase 0 checklist: done and pending'),('phase-tasks','Phases 1 to 4: task tags'),('phase1-plan','Phase 1 plan in detail'),('bench','Spark benchmark against the worker'),('phase2-plan','Phase 2 plan in detail'),('gold-dryrun','Gold marts dry run on real data'),('phase3-plan','Phase 3 plan in detail'),('phase4-plan','Phase 4 plan in detail')]),
   ('Target design','layers','#825578',[('arch-full','Full lakehouse architecture'),('medallion','Medallion architecture: how data changes form'),('layer-bronze','Bronze layer in detail'),('layer-silver','Silver layer in detail'),('layer-gold','Gold layer in detail'),('scd2','SCD Type 2: keeping every version')]),
   ('Cost and deploy','cloud','#32658A',[('cost','Monthly cost and credit runway'),('platforms-cost','Paid platforms: estimated cost'),('platforms-fit','Paid platforms: strengths and fit'),('free-offers','Free credits and trials per tool'),('deploy','Safe rollout runbook'),('deploy-adds','What the deploy added')]),
   ('Decisions and lessons','account_tree','#2E6B66',[('decisions','Decisions so far'),('borrowed','Practices from earlier projects')]),
   ('Sources','menu_book','#5A6370',[('glossary','Glossary'),('references','Sources'),('references-storm','Sources: the 15 December storm'),('credits','Image credits')])]
W,H=2400,924; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
COLS=3; gap=60; cw=(W-gap*(COLS-1))/COLS; HEAD=78; ROW=60; SEP=34
cols=[[] for _ in range(COLS)]; hts=[0]*COLS
k=0
for g in G:   # groups run down a column in order and move to the next column when the page is full
    h=HEAD+ROW*len(g[3])+SEP
    if hts[k]+h-SEP>H and hts[k]>0 and k<COLS-1: k+=1
    cols[k].append(g); hts[k]+=h
for ci,col in enumerate(cols):
    x=ci*(cw+gap); y=0
    for name,ic,c,items in col:
        d.rounded_rectangle([x,y,x+cw,y+60],radius=12,fill=c); paste(im,ic,'white',40,x+16,y+10); d.text((x+70,y+11),name,font=f(34,True),fill='white')
        y+=HEAD
        for sid,label in items:
            n=str(N[sid]); d.text((x+16,y+10),n,font=f(32,True),fill=c)
            d.text((x+80,y+10),label,font=f(32),fill=INK)
            d.line([(x,y+ROW-4),(x+cw,y+ROW-4)],fill=HAIR,width=2); y+=ROW
        y+=SEP
im.save(A+'project/appendix-toc.png'); print(W,H,hts)
