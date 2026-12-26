"""Draft task tags for Phases 1 to 4, grouped by part like the Phase 0 checklist. All planned; source: plan §Architecture,
§Data model, §Phased plan, §Portfolio deliverables, and repo D-015, D-020. Confirm at each gate."""
import os; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/scripts')
from icons import paste
from PIL import Image, ImageDraw, ImageFont
A=ROOT+'/assets/'
FR=A+'fonts/GoogleSans-Regular.ttf'; FB=A+'fonts/GoogleSans-Bold.ttf'
INK='#1B2430'; BODY='#5A6370'; HAIR='#D8DEE3'; SOFT='#F4F5F6'; BLUE='#32658A'; GREY='#89949D'; OCHRE='#896521'
f=lambda s,b=False: ImageFont.truetype(FB if b else FR,s)
PH=[('Phase 1','Build the lakehouse','Weeks 2 to 3','stream',True,[
      ('Host',['+Worker fits the small host','+Raw moves to object storage']),
      ('Benchmark',['+Redpanda, on demand','+Spark Streaming, same feeds','+Compare latency, cost, ops']),
      ('Lakehouse',['+Light worker writes bronze','+Silver positions, stop times','+Alerts SCD2, tolerant proto','+Compaction, snapshot expiry'])],
      'Replay of bronze rebuilds silver identically'),
    ('Phase 2','Reliability marts','Weeks 4 to 5','hub',True,[
      ('Models',['+dbt on DuckDB','+Stop arrivals, headways','+Trip outcomes','+Route reliability mart']),
      ('Quality',['+Match rate above 95%','+Plausibility, delay sanity','+dq_results table','+Public quality page'])],
      'DQ page green for 7 straight days'),
    ('Phase 3','Headline product','Week 6','directions_bus',True,[
      ('Product',['+Ghost-trip tracker','+Hand-check sheet','+Bunching hot spots','Live bunching radar','+Map replay']),
      ('Serving',['+Public dashboard, live 10 Dec','+Gold nightly, 10:30 am Sydney'])],
      'Ghost flags hand-checked on 20 trips'),
    ('Phase 4','Analyst, launch','Weeks 7 to 8','psychology',True,[
      ('Analyst',['+Text-to-SQL CLI','+Guardrails','+30-question eval set','+Eval on real data']),
      ('Launch',['+README rewrite','+Final report R4-01','+Decks, portfolio card'])],
      'One story across every product; 30 days of disk')]
TEAL='#2E6B66'
W,H=2400,924; im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
# legend
d.rounded_rectangle([0,6,140,40],radius=17,fill='white',outline=BLUE,width=3); d.text((22,8),'Planned',font=f(26,True),fill=BLUE)
d.text((160,6),'draft task, from the plan',font=f(28),fill=BODY); lx=160+d.textlength('draft task, from the plan',font=f(28))+40
d.rounded_rectangle([lx,6,lx+110,40],radius=17,fill=TEAL); d.text((lx+22,8),'Built',font=f(26,True),fill='white'); d.text((lx+128,6),'built and tested on real data, ahead of its phase',font=f(28),fill=BODY)
gap=24; cw=(W-4-gap*3)/4; top=64
for i,(p,name,wk,ic,nxt,groups,gate) in enumerate(PH):
    x0=i*(cw+gap); c=BLUE if nxt else GREY
    d.rounded_rectangle([x0,top,x0+cw,H-4],radius=14,fill='white',outline=HAIR,width=3)
    d.rounded_rectangle([x0,top,x0+cw,top+100],radius=14,fill=c); d.rectangle([x0,top+74,x0+cw,top+100],fill=c)
    paste(im,ic,'white',40,x0+18,top+14); d.text((x0+70,top+12),f'{p}  {name}',font=f(32,True),fill='white')
    d.text((x0+20,top+60),wk+(', gate passed' if nxt and p!='Phase 4' else (', now' if nxt else '')),font=f(26),fill='white')
    y=top+120
    for g,tags in groups:
        d.text((x0+20,y),g,font=f(27,True),fill=INK); y+=40
        tx=x0+20
        for t in tags:
            bt=t.startswith('+'); t=t.lstrip('+')
            tw=d.textlength(t,font=f(25))+36
            if tx+tw>x0+cw-16: tx=x0+20; y+=52
            if bt: d.rounded_rectangle([tx,y,tx+tw,y+42],radius=21,fill=TEAL); d.text((tx+18,y+7),t,font=f(25),fill='white')
            else: d.rounded_rectangle([tx,y,tx+tw,y+42],radius=21,fill='white',outline=c,width=3); d.text((tx+18,y+7),t,font=f(25),fill=c if nxt else INK)
            tx+=tw+10
        y+=66
    gy=H-4-118; d.line([(x0+16,gy),(x0+cw-16,gy)],fill=HAIR,width=2)
    d.polygon([(x0+34,gy+22),(x0+48,gy+36),(x0+34,gy+50),(x0+20,gy+36)],fill=c); d.text((x0+60,gy+18),'Gate',font=f(27,True),fill=INK)
    words=gate.split(); l1='';l2=''
    for w in words:
        if not l2 and d.textlength((l1+' '+w).strip(),font=f(25))<=cw-40: l1=(l1+' '+w).strip()
        else: l2=(l2+' '+w).strip()
    d.text((x0+20,gy+56),l1,font=f(25),fill=BODY); d.text((x0+20,gy+86),l2,font=f(25),fill=BODY)
    print(p,y,gy)
im.save(A+'project/phase-tasks-draft.png'); print(W,H)
