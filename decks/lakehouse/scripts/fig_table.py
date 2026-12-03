"""Appendix tables drawn as cards: icon, title, what, and a status chip or a short reading. One spec per slide."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys, json; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; SOFT='#F4F5F6'
KIND={'done':'#2E6B66','open':'#896521','risk':'#B23A2E','info':'#32658A','plain':'#5A6370'}
CHIPICON={'done':'check_circle','open':'schedule','risk':'warning','info':'query_stats'}
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)

def wrap(d,text,font,width):
    out=[]; line=''
    for w in text.split():
        t=(line+' '+w).strip()
        if d.textlength(t,font=font)<=width: line=t
        else: out.append(line); line=w
    out.append(line); return out

def draw(spec,out):
    W,H=2400,924; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
    cols=spec['columns']; X=[140,800,1720]; WID=[620,860,660]
    for x,c in zip(X,cols): d.text((x,0),c.upper(),font=f(28,True),fill=BODY)
    rows=spec['rows']; G=18; top=52; RH=(H-top-G*(len(rows)-1)-4)/len(rows)
    y=top
    for r in rows:
        k=r.get('kind','plain'); c=KIND[k]
        d.rounded_rectangle([0,y,W-4,y+RH],radius=14,fill='white',outline=HAIR,width=3); d.rectangle([0,y+10,8,y+RH-10],fill=c)
        t=y+(RH-80)/2; d.rounded_rectangle([30,t,110,t+80],radius=14,fill=c); paste(im,r['icon'],'white',52,44,t+14)
        tl=wrap(d,r['title'],f(40,True),WID[0]); ty=y+(RH-len(tl)*50)/2
        for j,l in enumerate(tl): d.text((X[0],ty+j*50),l,font=f(40,True),fill=INK)
        wl=wrap(d,r['what'],f(34),WID[1]); wy=y+(RH-len(wl)*46)/2
        for j,l in enumerate(wl): d.text((X[1],wy+j*46),l,font=f(34),fill=BODY)
        if r.get('chip'):
            fn=f(30,True); sw=d.textlength(r['chip'],font=fn)+82; sx=X[2]; cy=y+RH/2
            if k=='done': d.rounded_rectangle([sx,cy-27,sx+sw,cy+27],radius=27,fill=c); col='white'
            else: d.rounded_rectangle([sx,cy-27,sx+sw,cy+27],radius=27,fill='white',outline=c,width=4); col=c
            paste(im,CHIPICON[k],col,32,sx+16,cy-16); d.text((sx+58,cy-18),r['chip'],font=fn,fill=col)
            if r.get('note'):
                for j,l in enumerate(wrap(d,r['note'],f(30),WID[2]-sw-24)[:2]): d.text((sx+sw+24,cy-(18 if len(wrap(d,r['note'],f(30),WID[2]-sw-24))==1 else 38)+j*40),l,font=f(30),fill=BODY)
        else:
            nl=wrap(d,r['note'],f(33,True),WID[2]); ny=y+(RH-len(nl)*46)/2
            for j,l in enumerate(nl): d.text((X[2],ny+j*46),l,font=f(33,True),fill=c if k!='plain' else INK)
        y+=RH+G
    im.save(A+'project/'+out); print(out,W,H)

SPECS=json.load(open(ROOT+'/scripts/appendix-tables.json'))
for name,spec in SPECS.items(): draw(spec,name)
