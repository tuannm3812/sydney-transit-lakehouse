"""Appendix: SCD Type 2 explained with one illustrative route change, plus Type 0/1/2 compared and where the project uses each.
Example rows are illustrative (no route change captured yet). Usage: plan has service_alert as SCD2 (D-020 row in phase1 plan);
timetable versions keyed by zip sha256 (repo 83592ba docs/7_data_model.md); dim_route/dim_stop SCD2 is this deck's proposal.
Canvas 2400x1012 fills the full-width box when the slide has no subtitle."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from diag import *
W,H=2400,1012
C=Canvas(W,H); d=C.d
GREY='#9AA3AB'; CUR='#E6F0EF'; OLD='#F1F3F5'; CHG='#F6EDD6'
# legend, one row on top
x=0
for t,c,fl in [('Current version',TEAL,CUR),('Closed version',GREY,OLD),('Changed value',OCHRE,CHG)]:
    d.rounded_rectangle([x,4,x+30,32],radius=6,fill=fl,outline=c,width=3); C.text(x+42,4,t,24,BODY); x+=42+C.tw(t,f(24))+40
C.text(x,4,'Example rows are illustrative: no route change has been captured yet',24,BODY)
TOP=52; P=24
# ---------- left: worked example ----------
L0,L1=0,1470
C.panel(L0,TOP,L1,H-2,'SCD Type 2 in one example: a route gets a new terminus',SLATE,'history',h=52,size=28)
cols=[('route_sk',175),('route_id',165),('terminus',255),('valid_from',245),('valid_to',245),('is_current',185)]
X=L0+P+30; XR=L1-P-30
sc=(XR-X)/sum(w for _,w in cols); cols=[(n,w*sc) for n,w in cols]
TW=sum(w for _,w in cols); RH=54
def tbl(x0,y0,rows,title):
    C.text(x0,y0,title,28,INK,True); y=y0+44
    d.rounded_rectangle([x0,y,x0+TW,y+46],radius=8,fill=GOLD); xx=x0
    for n,w in cols: C.text(xx+16,y+9,n,24,'white',code=True); xx+=w
    y+=48
    for r,state,chg in rows:
        fl=CUR if state=='cur' else OLD; oc=TEAL if state=='cur' else GREY
        d.rectangle([x0,y,x0+TW,y+RH],fill=fl); d.rectangle([x0,y,x0+8,y+RH],fill=oc); xx=x0
        for (n,w),v in zip(cols,r):
            if n in chg: d.rectangle([xx+5,y+6,xx+w-7,y+RH-6],fill=CHG,outline=OCHRE,width=2)
            C.text(xx+16,y+13,v,24,INK if state=='cur' else BODY,code=True); xx+=w
        y+=RH+4
    return y
X=L0+P+30; XR=L1-P-30; y=TOP+52+P+4
y=tbl(X,y,[(['101','R1','Central','2026-12-01','9999-12-31','true'],'cur',())],'Before: one row for route R1')
ax=X+70; C.arrow([(ax,y+8),(ax,y+78)],OCHRE,5,hs=14)
C.text(ax+34,y+26,'A new timetable from 15 Dec ends route R1 at Town Hall',26,OCHRE,True)
y+=92
y=tbl(X,y,[(['101','R1','Central','2026-12-01','2026-12-15','false'],'old',('valid_to','is_current')),
           (['102','R1','Town Hall','2026-12-15','9999-12-31','true'],'cur',('route_sk','terminus','valid_from'))],
      'After: the old row is closed and a new row opens')
# load steps as a numbered row
y+=26; C.text(X,y,'What each load does',28,INK,True); y+=46
steps=['Compare the incoming route with the current row','If a tracked value changed, close the current row','Insert the new version with a new route_sk','Never update or delete a closed row']
gw=18; sw=(XR-X-3*gw)/4; sh=104
for k,t in enumerate(steps):
    x0=X+k*(sw+gw); C.box(x0,y,x0+sw,y+sh,PLUM,fill='white',w=2,r=10)
    d.ellipse([x0+12,y+14,x0+46,y+48],fill=PLUM); C.text(x0+29,y+31,str(k+1),22,'white',True,anchor='mm')
    C.para(x0+58,y+12,t,sw-70,22,INK,lh=29)
y+=sh+26
# fact join
C.text(X,y,'Facts join the version that was true on their service date',28,INK,True); y+=50
for k,(dt,sk) in enumerate([('trip on 10 Dec','route_sk 101  (Central)'),('trip on 20 Dec','route_sk 102  (Town Hall)')]):
    xx=X
    w=C.chip(xx,y,'fct_trip_outcome, '+dt,GOLD,23,code=True,fill='#FFF6DF')
    C.arrow([(xx+w+8,y+19),(xx+w+48,y+19)],LINE,4,hs=12)
    C.chip(xx+w+56,y,sk,GREY if k==0 else TEAL,23,code=True,fill=OLD if k==0 else CUR)
    y+=50
y+=10
C.text(X,y,'join rule:  service_date >= valid_from  and  service_date < valid_to',24,BODY,code=True)
LEFT_END=y+30
# ---------- right: types compared ----------
R0=L1+30; R1=W-2
C.panel(R0,TOP,R1,H-2,'Three ways to handle change',SLATE,'layers',h=52,size=28)
cards=[('Type 0','Keep the original','Never updated; the history is the data',[('Live',TEAL,'Raw snapshot files, kept as landed')]),
       ('Type 1','Overwrite','Old values are lost; past days change',[('Avoided',GREY,'Past results must not move')]),
       ('Type 2','Add a row per version','Full history with valid_from, valid_to',[('Built',TEAL,'Service alerts; timetable versions'),('Proposed',OCHRE,'dim_route and dim_stop in gold')])]
y=TOP+52+P; gap=18; why=130
hs=[150+44*len(u) for *_,u in cards]; extra=(H-2-P-why-y-gap*3-sum(hs))/3
for (ty,name,rule,uses),h in zip(cards,hs):
    h+=extra
    C.box(R0+P,y,R1-P,y+h,HAIR,fill='white',w=3,r=12); d.rectangle([R0+P,y+10,R0+P+8,y+h-10],fill=GOLD if ty=='Type 2' else SLATE)
    C.text(R0+P+30,y+18,ty,30,INK,True); C.text(R0+P+30+C.tw(ty,f(30,True))+18,y+21,name,28,BODY)
    C.text(R0+P+30,y+68,rule,25,BODY)
    yy=y+116
    for tag,c,use in uses:
        tw=C.tw(tag,f(22,True))+28; tx=R0+P+30
        d.rounded_rectangle([tx,yy,tx+tw,yy+36],radius=18,fill=c); C.text(tx+14,yy+5,tag,22,'white',True)
        C.text(tx+tw+14,yy+4,use,25,INK); yy+=44
    y+=h+gap
d.rounded_rectangle([R0+P,y,R1-P,H-2-P],radius=12,fill='#FBF6EA')
C.para(R0+P+24,y+20,'Why it matters here: a ghost-trip or on-time rate for a past day must use the route and stops in force that day.',R1-P-(R0+P)-48,27,INK,lh=36)
C.im.save(A+'project/scd2-explainer.png'); print('ok',LEFT_END)
