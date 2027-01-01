from pathlib import Path
import json, csv, math, sys
P=Path(sys.argv[1]).resolve(); P.mkdir(parents=True,exist_ok=True); CAND=P/'candidates'; CAND.mkdir(exist_ok=True)
profiles=[('01_Glide',.23,0,0,.24),('02_Snap',.41,0,0,.12),('03_Lead',.28,-.75,0,.20),('04_Tail',.28,.75,0,.20),('05_Twin',-.28,0,-3,.16),('06_Hero',-.30,0,0,.30)]
def clamp(x,a,b):return max(a,min(b,x))
def warp(u,k,b,q,s):
 y=2*u-1
 return u+16*k*clamp(s,0,1)*u*u*(1-u)*(1-u)*y*(1+b*y+q*y*y)
def mix(u,c,w):
 c=clamp(c,.2,.8);w=clamp(w,.05,.4);v=clamp((u-c+.5*w)/w,0,1)
 return v*v*(3-2*v)
def expr(v):return 'Input { Expression = '+json.dumps(v)+' }'
def const(v):return 'Input { Value = '+(json.dumps(v) if isinstance(v,str) else str(v))+' }'
rows=[]; report=[]
for name,k,b,q,w0 in profiles:
 C='DSR'+name[:2]+'Ctl'; A=C+'A'; B=C+'B'; M=C+'Mix'
 u=f'{C}.NumberIn4'; y=f'(2*{u}-1)'; s=f'min(1,max(0,{C}.NumberIn1))'; d=f'max(0,{C}.NumberIn5)';
 bump=f'{d}*16*({k})*{s}*({u})^2*(1-{u})^2*{y}*(1+({b})*{y}+({q})*{y}^2)'
 c=f'min(0.8,max(0.2,{C}.NumberIn2))'; w=f'min(0.4,max(0.05,{C}.NumberIn3))'; v=f'min(1,max(0,({u}-{c}+0.5*{w})/{w}))'
 inputs=[f'NumberIn1 = {const(1)}',f'NumberIn2 = {const(.5)}',f'NumberIn3 = {const(w0)}',f'NumberIn4 = {expr("min(1,max(0,(time-comp.GlobalStart)/max(1,comp.GlobalEnd-comp.GlobalStart)))")}',f'NumberIn5 = {expr("max(0,comp.GlobalEnd-comp.GlobalStart)")}',f'NumberIn6 = {const(0)}',f'NumberIn7 = {const(0)}']
 for i,label in enumerate(['Strength','Blend center','Blend width','Phase (internal)','Span (internal)','A calibration (internal)','B calibration (internal)'],1):inputs.append(f'NameforNumber{i} = {const(label)}')
 block=['{ Tools = ordered() {',f'{C} = Custom {{ Inputs = {{'+',\n'.join(inputs)+'}, ViewInfo = OperatorInfo { Pos = { 0, -100 } } },',f'{A} = TimeStretcher {{ Inputs = {{ SourceTime = {expr("time+"+C+".NumberIn6+"+bump)}, InterpolateBetweenFrames = {const(0)} }}, ViewInfo = OperatorInfo {{ Pos = {{ 0, 0 }} }} }},',f'{B} = TimeStretcher {{ Inputs = {{ SourceTime = {expr("time+"+C+".NumberIn7+"+bump)}, InterpolateBetweenFrames = {const(0)} }}, ViewInfo = OperatorInfo {{ Pos = {{ 0, 70 }} }} }},',f'{M} = Dissolve {{ Inputs = {{ Background = Input {{ SourceOp = "{A}", Source = "Output" }}, Foreground = Input {{ SourceOp = "{B}", Source = "Output" }}, Mix = {expr(v+"*"+v+"*(3-2*"+v+")")} }}, ViewInfo = OperatorInfo {{ Pos = {{ 130, 0 }} }} }}','} }']
 (CAND/(name+'.setting')).write_text('\n'.join(block)+'\n')
 low=10.;high=-10.; displ=0; tests=0
 for strength in [i/10 for i in range(11)]:
  vals=[warp(i/10000,k,b,q,strength) for i in range(10001)]
  assert vals[0]==0 and vals[-1]==1 and all(0<=x<=1 for x in vals)
  ds=[(r-l)*10000 for l,r in zip(vals,vals[1:])];assert min(ds)>0.30 and max(ds)<1.9
  assert abs(ds[0]-1)<.01 and abs(ds[-1]-1)<.01
  if strength==0:assert max(abs(x-i/10000)for i,x in enumerate(vals))<1e-12
  low=min(low,min(ds));high=max(high,max(ds));displ=max(displ,max(abs(x-i/10000)for i,x in enumerate(vals)));tests+=1
  for n in (12,20,24,32,40,60):
   vs=[warp(i/(n-1),k,b,q,strength)*(n-1) for i in range(n)]
   assert vs[0]==0 and vs[-1]==n-1 and all(a<b for a,b in zip(vs,vs[1:]));assert all(0<=x<=n-1 for x in vs)
   for cc in (.2,.5,.8):
    for ww in (.05,w0,.4):
     ms=[mix(i/(n-1),cc,ww) for i in range(n)];assert abs(ms[0])<1e-12 and abs(ms[-1]-1)<1e-12 and all(a<=b for a,b in zip(ms,ms[1:]));tests+=1
   if strength==1:rows += [(name,n,i,round(src,6),int(src+.5),round(mix(i/(n-1),.5,w0),6)) for i,src in enumerate(vs)]
 report.append(dict(name=name,min_rate=round(low,6),max_rate=round(high,6),max_displacement_fraction=round(displ,6),checks=tests))
with (P/'expected_frames.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['profile','transition_frames','output_index','source_index_relative','nearest_relative','incoming_mix']);w.writerows(rows)
(P/'offline_qa.json').write_text(json.dumps({'status':'PASS_OFFLINE_ONLY','profiles':report,'total_checks':sum(x['checks'] for x in report),'native_resolve':'NOT_TESTED'},indent=2))
print(json.dumps(report,indent=2))
