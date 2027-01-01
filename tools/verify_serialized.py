from pathlib import Path
from types import SimpleNamespace
import re, json, math, ast, sys
P=Path(sys.argv[1]).resolve()
PARAMS=[(.23,0,0,.24),(.41,0,0,.12),(.28,-.75,0,.20),(.28,.75,0,.20),(-.28,0,-3,.16),(-.30,0,0,.30)]
count=0
for p,(k,b,q,w0) in zip(sorted((P/'candidates').glob('*.setting')),PARAMS):
 s=p.read_text(); unquoted=re.sub(r'"(?:\\.|[^"\\])*"','""',s)
 stack=[];pairs={')':'(',']':'[','}':'{'}
 for c in unquoted:
  if c in '([{':stack.append(c)
  elif c in ')]}': assert stack and stack.pop()==pairs[c],p.name
 assert not stack
 names=re.findall(r'(?m)^([A-Za-z0-9]+) = (?:Custom|TimeStretcher|Dissolve) \{',s);assert len(names)==4
 assert set(re.findall(r'SourceOp = "([A-Za-z0-9]+)"',s)) == set(names[1:3])
 es=[json.loads(i) for i in re.findall(r'Expression = ("(?:\\.|[^"\\])*")',s)];assert len(es)==5
 for e in es:
  tree=ast.parse(e.replace('^','**'),mode='eval'); allowed=(ast.Expression,ast.Call,ast.Name,ast.Load,ast.BinOp,ast.Add,ast.Sub,ast.Mult,ast.Div,ast.Pow,ast.UnaryOp,ast.USub,ast.Constant,ast.Attribute)
  assert all(isinstance(n,allowed) for n in ast.walk(tree)); assert not any(isinstance(n,ast.Attribute) and n.attr.startswith('_') for n in ast.walk(tree))
 codes=[compile(e.replace('^','**'),'<own candidate expression>','eval') for e in es]
 for length in (20,32,40,48):
  for start in (0,137):
   for strength in (0,.4,1):
    nspan=length-1
    for i in range(length):
     ctl=SimpleNamespace(NumberIn1=strength,NumberIn2=.5,NumberIn3=w0,NumberIn4=0,NumberIn5=0,NumberIn6=0,NumberIn7=0)
     scope={'__builtins__':{},'min':min,'max':max,'time':start+i,'comp':SimpleNamespace(GlobalStart=start,GlobalEnd=start+nspan),names[0]:ctl}
     ctl.NumberIn4=eval(codes[0],scope);ctl.NumberIn5=eval(codes[1],scope)
     u=i/nspan; y=2*u-1
     expected=start+nspan*(u+16*k*strength*u*u*(1-u)**2*y*(1+b*y+q*y*y))
     assert math.isclose(eval(codes[2],scope),expected,abs_tol=1e-10)
     assert math.isclose(eval(codes[3],scope),expected,abs_tol=1e-10)
     x=max(0,min(1,(u-.5+.5*w0)/w0));assert math.isclose(eval(codes[4],scope),x*x*(3-2*x),abs_tol=1e-10);count+=1
 print('PASS',p.name,'four tools / expression parity')
(P/'serialized_qa.json').write_text(json.dumps({'status':'PASS_OFFLINE_ONLY','expression_cases':count,'native_resolve':'NOT_TESTED'},indent=2)); print(count,'expression cases passed')
