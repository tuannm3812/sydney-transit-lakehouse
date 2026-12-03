"""Deploy runbook for new feeds (commit 1b25b97, 17 Nov): five steps with a gate, the hold branch, guardrails and what happened.
Source: repo docs/6_deployment.md, D-019, D-020; commits 1b25b97 and 6bf0af2."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'; FC=A+'fonts/GoogleSansCode-Regular.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; SOFT='#F4F5F6'; BLUE='#32658A'; TEAL='#2E6B66'; OCHRE='#896521'; PLUM='#825578'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s); fc=lambda s: ImageFont.truetype(FC,s)
def wrap(d,text,font,width):
    out=[]; line=''
    for w in text.split():
        t=(line+' '+w).strip()
        if d.textlength(t,font=font)<=width: line=t
        else: out.append(line); line=w
    return out+[line]
W,H=2400,924; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
STEPS=[('Sync','Fetch the branch, pull fast-forward only, confirm HEAD is 1b25b97','git pull --ff-only'),
 ('Build','Rebuild the collector and check images; the old process keeps running','compose build'),
 ('Probe new feeds','Only alerts and the timetable: the running collector already holds the quota','checks quota --probe'),
 ('Gate','Restart only if both probes return 200',None),
 ('Restart, verify','After about 3 minutes: health, logs, memory, disk, newest manifest lines','checks capture')]
n=5; gap=40; cw=(W-4-gap*(n-1))/n; top=0; ch=470
for i,(t,txt,cmd) in enumerate(STEPS):
    x=i*(cw+gap); gate=t=='Gate'; c=OCHRE if gate else (TEAL if i==4 else BLUE)
    d.rounded_rectangle([x,top,x+cw,top+ch],radius=16,fill='#F6F0E3' if gate else 'white',outline=c,width=4 if gate else 3)
    d.ellipse([x+22,top+22,x+74,top+74],fill=c); s=str(i+1); d.text((x+48-d.textlength(s,font=f(30,True))/2,top+28),s,font=f(30,True),fill='white')
    d.text((x+90,top+26),t,font=f(36,True),fill=INK)
    for j,l in enumerate(wrap(d,txt,f(32),cw-48)): d.text((x+24,top+104+j*46),l,font=f(32),fill=BODY)
    if cmd: d.rounded_rectangle([x+20,top+ch-80,x+cw-20,top+ch-24],radius=10,fill=SOFT); d.text((x+36,top+ch-68),cmd,font=fc(28),fill=INK)
    else:
        d.text((x+24,top+ch-120),'Yes: go to step 5',font=f(30,True),fill=TEAL); d.text((x+24,top+ch-76),'No: hold and report',font=f(30,True),fill=PLUM)
    if i<n-1:
        ax=x+cw+6; ay=top+ch/2; d.line([(ax,ay),(ax+gap-16,ay)],fill=HAIR,width=5); d.polygon([(ax+gap-12,ay),(ax+gap-24,ay-10),(ax+gap-24,ay+10)],fill='#89949D')
# lower row
y=ch+40; bw=(W-4-2*gap)/3; bh=H-4-y
boxes=[('Hold and report',PLUM,'#F3EDF2','warning',['The old collector keeps running','Record the status code and the first 300 characters of the body','No restart until the probe passes']),
 ('Guardrails on every step',BLUE,'#EEF3F7','engineering',['.env and the API key are never printed','No AWS settings change during the deploy','Capture never pauses: restart only after the gate']),
 ('What happened on 17 Nov',TEAL,'#EDF4F3','check_circle',['Both new feeds returned 200; collector restarted on 1b25b97','The first live hour exposed the alerts decode issue','Fixed in 6bf0af2 (D-020); now 8 feeds landing'])]
for i,(t,c,bg,ic,lines) in enumerate(boxes):
    x=i*(bw+gap); d.rounded_rectangle([x,y,x+bw,y+bh],radius=16,fill=bg); d.rectangle([x,y+12,x+8,y+bh-12],fill=c)
    paste(im,ic,c,40,x+28,y+24); d.text((x+80,y+24),t,font=f(34,True),fill=c)
    yy=y+90
    for l in lines:
        wl=wrap(d,l,f(29),bw-80); d.ellipse([x+32,yy+14,x+42,yy+24],fill=c)
        for j,s in enumerate(wl): d.text((x+58,yy+j*40),s,font=f(29),fill=INK)
        yy+=len(wl)*40+14
    print(t,yy-y,bh)
im.save(A+'project/deploy-gate.png'); print(W,H)
