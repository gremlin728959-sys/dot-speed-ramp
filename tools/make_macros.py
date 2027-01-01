from pathlib import Path
import re,sys
root=Path(sys.argv[1]).resolve(); dst=root/'templates'
dst.mkdir(exist_ok=True)
for path in sorted((root/'candidates').glob('*.setting')):
 name=path.stem; prefix='DSR'+name[:2]+'Ctl'; group='DotSpeedRamp'+name.split('_',1)[1]
 src=path.read_text().strip()
 body=src[len('{ Tools = ordered() {'):-len('} }')].strip()
 # macro wrapper using exact Fusion types documented/observed in native host.
 # InstanceInput exposes two sources plus three bounded controls; source remap
 # and blend expressions are independently validated original candidates.
 s='''{
 Tools = ordered() {
  GROUP = MacroOperator {
   Inputs = ordered() {
    MainInput1 = InstanceInput { SourceOp = "PREFIXA", Source = "Input" },
    MainInput2 = InstanceInput { SourceOp = "PREFIXB", Source = "Input" },
    Strength = InstanceInput { SourceOp = "PREFIX", Source = "NumberIn1", Name = "Strength", Default = 1, MIN = 0, MAX = 1 },
    BlendCenter = InstanceInput { SourceOp = "PREFIX", Source = "NumberIn2", Name = "Blend center", Default = 0.5, MIN = 0.2, MAX = 0.8 },
    BlendWidth = InstanceInput { SourceOp = "PREFIX", Source = "NumberIn3", Name = "Blend width", Default = WIDTH, MIN = 0.05, MAX = 0.4 }
   },
   Outputs = { MainOutput1 = InstanceOutput { SourceOp = "PREFIXMix", Source = "Output" } },
   ViewInfo = GroupInfo { Pos = { 0, 0 } },
   Tools = ordered() {
BODY
   }
  }
 }
}
'''
 width=re.search(r'NumberIn3 = Input \{ Value = ([\d.]+)',body)[1]
 s=s.replace('GROUP',group).replace('PREFIX',prefix).replace('WIDTH',width).replace('BODY',body)
 (dst/f'Dot Speed Ramp - {name.split("_",1)[1]}.setting').write_text(s)
 print(name,len(s))
