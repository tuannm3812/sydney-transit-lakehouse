"""Shared drawing helpers for the appendix diagrams (palette A, metal layer colours)."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from colours import mode_badge
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'; FC=A+'fonts/GoogleSansCode-Regular.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; SOFT='#F4F5F6'; LINE='#89949D'
TEAL='#2E6B66'; PLUM='#825578'; SLATE='#526174'; BLUE='#32658A'; OCHRE='#896521'
BRONZE='#9C6430'; SILVER='#7A858F'; GOLD='#A27C10'
def f(s,b=False,code=False): return ImageFont.truetype(FC if code else (FB if b else FR),s)
class Canvas:
    def __init__(s,W,H):
        s.W,s.H=W,H; s.im=Image.new('RGB',(W,H),'white'); s.d=ImageDraw.Draw(s.im)
    def logo(s,path,x,y,h,right=False):
        L=Image.open(A+path).convert('RGBA'); L=L.crop(L.getbbox()); w=int(L.width*h/L.height); L=L.resize((w,int(h)),Image.LANCZOS)
        s.im.paste(L,(int(x-w if right else x),int(y)),L); return w
    def icon(s,name,c,size,x,y): paste(s.im,name,c,size,x,y)
    def badge(s,mode,x,y,size): mode_badge(s.im,mode,x,y,size)
    def tw(s,t,font): return s.d.textlength(t,font=font)
    def text(s,x,y,t,size=22,col=INK,bold=False,code=False,anchor=None):
        s.d.text((x,y),t,font=f(size,bold,code),fill=col,anchor=anchor)
    def wrap(s,t,font,width):
        out=[]; line=''
        for w in t.split():
            u=(line+' '+w).strip()
            if s.d.textlength(u,font=font)<=width: line=u
            else: out.append(line); line=w
        return out+[line]
    def para(s,x,y,t,width,size=21,col=BODY,lh=None,bold=False):
        lh=lh or size+6
        for l in s.wrap(t,f(size,bold),width): s.d.text((x,y),l,font=f(size,bold),fill=col); y+=lh
        return y
    def box(s,x0,y0,x1,y1,c,fill='white',w=3,r=12):
        s.d.rounded_rectangle([x0,y0,x1,y1],radius=r,fill=fill,outline=c,width=w)
    def header(s,x0,y0,x1,t,c,h=44,size=25,icon=None):
        s.d.rounded_rectangle([x0,y0,x1,y0+h],radius=12,fill=c); s.d.rectangle([x0,y0+h-14,x1,y0+h],fill=c)
        tx=x0+14
        if icon: s.icon(icon,'white',h-16,x0+12,y0+8); tx=x0+h+4
        s.d.text((tx,y0+(h-size)/2-2),t,font=f(size,True),fill='white')
    def panel(s,x0,y0,x1,y1,t,c,icon=None,fill='white',h=44,size=25):
        s.box(x0,y0,x1,y1,c,fill=fill); s.header(x0,y0,x1,t,c,h,size,icon)
    def chip(s,x,y,t,c,size=20,code=True,fill='white'):
        w=s.tw(t,f(size,code=code))+20
        s.d.rounded_rectangle([x,y,x+w,y+size+14],radius=8,fill=fill,outline=c,width=2)
        s.d.text((x+10,y+5),t,font=f(size,code=code),fill=INK); return w
    def arrow(s,pts,c=LINE,w=4,dash=False,head=True,hs=12):
        if dash:
            for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
                L=((x1-x0)**2+(y1-y0)**2)**.5; n=max(1,int(L/16))
                for i in range(0,n,2):
                    a=i/n; b=min(1,(i+1)/n); s.d.line([(x0+(x1-x0)*a,y0+(y1-y0)*a),(x0+(x1-x0)*b,y0+(y1-y0)*b)],fill=c,width=w)
        else:
            q=list(pts)
            if head and len(q)>=2:   # stop the shaft at the arrowhead base so the line never pokes past the tip
                (x0,y0),(x1,y1)=q[-2],q[-1]
                if x1==x0: q[-1]=(x1,y1-(hs-2)*(1 if y1>y0 else -1))
                else: q[-1]=(x1-(hs-2)*(1 if x1>x0 else -1),y1)
            s.d.line(q,fill=c,width=w,joint='curve')
            for (px,py) in q[1:-1]: s.d.ellipse([px-w/2+0.5,py-w/2+0.5,px+w/2-0.5,py+w/2-0.5],fill=c)
        if head:
            (x0,y0),(x1,y1)=pts[-2],pts[-1]
            if x1==x0: dy=1 if y1>y0 else -1; s.d.polygon([(x1,y1),(x1-hs*.8,y1-hs*dy),(x1+hs*.8,y1-hs*dy)],fill=c)
            else: dx=1 if x1>x0 else -1; s.d.polygon([(x1,y1),(x1-hs*dx,y1-hs*.8),(x1-hs*dx,y1+hs*.8)],fill=c)
    def label(s,x,y,t,c=BODY,size=19):
        w=s.tw(t,f(size,True)); s.d.rectangle([x-w/2-6,y-2,x+w/2+6,y+size+4],fill='white'); s.d.text((x-w/2,y),t,font=f(size,True),fill=c)
