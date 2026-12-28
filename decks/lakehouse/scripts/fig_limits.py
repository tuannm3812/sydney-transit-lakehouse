"""Limits and next steps: each limit of the results, why it matters, and the step that answers it.
Sources: R4-01 Limits and Next steps (docs/reports/final-report-20261214.md), docs/15_phase4.md section 7 (host prices),
STATUS.md Phase 4 (page load on a slow phone)."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from diag import *
W,H=2400,924; C=Canvas(W,H); d=C.d
AMBER='#8A5A00'; AFILL='#FBEFD9'
X=[0,980,1660]; HEADS=['What we cannot say yet','Why it matters','What comes next']
for x,t in zip(X,HEADS): C.text(x+(96 if x==0 else 24),4,t,30,BODY,True)
rows=[('directions_bus','Whether a ghost trip really did not run','98 of the 400 are not hand-checked','A bus can run with its tracker off','Check the 98 that left the feed early',''),
      ('query_stats','What happened to the other 18% of trips','Only 82% of timetabled trips could be checked','Shares cover checked trips only','Always quote the 82% beside the shares',''),
      ('calendar_month','Whether eleven days show a normal season','30 Nov to 10 Dec, with no holidays','Holidays and winter may look different','Repeat the report as the record grows',''),
      ('psychology','How the analyst does on fresh questions','30 of 30 came after tuning on the same 30','The score is likely too high','Test it on questions it has not seen',''),
      ('cloud','Where it runs once the credits end','AWS credits run out late January to early March','No host means no new history','Choose paid AWS or Hetzner','by mid-January 2027')]
top=54; g=14; rh=(H-4-top-g*(len(rows)-1))/len(rows)
for i,(ic,t,s,why,nx,nx2) in enumerate(rows):
    y=top+i*(rh+g); last=i==len(rows)-1
    d.rounded_rectangle([0,y,W-4,y+rh],radius=14,fill=AFILL if last else 'white',outline='#E8A33D' if last else HAIR,width=3)
    d.rounded_rectangle([20,y+rh/2-34,88,y+rh/2+34],radius=12,fill='white' if last else SOFT); C.icon(ic,AMBER if last else SLATE,44,32,y+rh/2-22)
    C.text(112,y+rh/2-48,t,36,INK,True); C.text(112,y+rh/2+6,s,30,BODY)
    C.para(X[1]+24,y+rh/2-20,why,X[2]-X[1]-60,31,INK,lh=40)
    x=X[2]+24; d.polygon([(x,y+rh/2-16),(x+20,y+rh/2),(x,y+rh/2+16)],fill=AMBER if last else BLUE)
    if nx2: C.text(x+40,y+rh/2-44,nx,33,AMBER,True); C.text(x+40,y+rh/2+2,nx2,33,AMBER,True)
    else: C.text(x+40,y+rh/2-22,nx,33,BLUE,True)
C.im.save(A+'project/limits-next.png'); print(W,H)
