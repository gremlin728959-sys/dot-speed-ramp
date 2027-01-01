from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import numpy as np, math,subprocess,sys,shutil
P=Path(sys.argv[1]).resolve(); P.mkdir(parents=True,exist_ok=True); FF=shutil.which('ffmpeg'); assert FF, 'Install FFmpeg separately and add it to PATH'
W,H=960,540; F=470.; N=270
X,Y=np.meshgrid(np.linspace(-1,1,W),np.linspace(-1,1,H));vig=np.clip(1-.48*(X*X+Y*Y),.35,1)
def scene(s,t):
    # a fictional architectural light-tunnel; camera flies along the corridor
    warm=s==1
    bg=np.array((34,17,14) if warm else (12,22,32))
    sky=np.array((40,27,19) if warm else (13,38,53))
    g=np.clip((1-np.abs(Y+.15))*0.9,0,1)
    arr=np.uint8(np.clip((bg[None,None,:]+g[:,:,None]*sky[None,None,:])*vig[:,:,None],0,255))
    im=Image.fromarray(arr,'RGB'); d=ImageDraw.Draw(im); lights=Image.new('RGB',(W,H)); ld=ImageDraw.Draw(lights)
    cz=t*18
    cx=.42*math.sin(t*1.35+s*.33);cy=.24*math.sin(t*1.05)
    roll=(.045 if warm else -.055)*math.sin(t*1.8)
    cos,sin=math.cos(roll),math.sin(roll)
    near=.6
    faces=[]
    def proj(v):
      x,y,z=v;z-=cz;x-=cx;y-=cy
      if z<=near:return None
      xx=F*x/z;yy=F*y/z
      return (W*.5+xx*cos-yy*sin,H*.48-xx*sin-yy*cos)
    def poly(verts,col,luminous=False):
      pts=[proj(v) for v in verts]
      if all(pt is not None for pt in pts): faces.append((sum(v[2]-cz for v in verts)/len(verts),pts,col,luminous))
    def beam(x1,y1,x2,y2,z,depth,col,luminous=False):
      poly([(x1,y1,z),(x2,y2,z),(x2,y2,z+depth),(x1,y1,z+depth)],col,luminous)
    # corridor shell, flush floor and side panels with depth-separated sections
    base_start=int((cz+near)/4)*4+4
    wall= (47,31,25) if warm else (24,43,57)
    floor= (47,38,36) if warm else (25,34,42)
    roof= (36,27,24) if warm else (14,25,38)
    edge= (103,69,46) if warm else (44,83,102)
    accent=(255,157,53) if warm else (48,211,255)
    white=(255,228,190) if warm else (185,241,255)
    for k in range(23):
      z=base_start+k*4
      depth=4.0
      # perspective depth attenuation toward vanishing point
      fade=max(.25,min(1,1-(z-cz)/120))
      shade=lambda c,m=1:tuple(round(v*fade*m) for v in c)
      poly([(-4,-2.8,z),(4,-2.8,z),(4,-2.8,z+depth),(-4,-2.8,z+depth)],shade(floor))
      poly([(-4,-2.8,z),(-4,3,z),(-4,3,z+depth),(-4,-2.8,z+depth)],shade(wall))
      poly([(4,-2.8,z),(4,3,z),(4,3,z+depth),(4,-2.8,z+depth)],shade(wall,.85))
      poly([(-4,3,z),(4,3,z),(4,3,z+depth),(-4,3,z+depth)],shade(roof))
      # illuminated continuous lane rails and segmented flooring
      for xx in (-2.45,2.45):
        beam(xx,-2.78,xx+.055,-2.78,z,3.8,shade(accent),True)
      for xx in [-3.6,-1.15,0,1.15,3.6]:
        beam(xx,-2.79,xx+.018,-2.79,z,3.9,shade(edge,.55))
      beam(-4,-2.77,4,-2.77,z,.035,shade(edge,.9))
      # three-part angular arch with chamfered geometry and side face
      # two layers for perspective rim and dark metal column
      for sign in (-1,1):
        for x,y,xx,yy in ((sign*3.85,-2.72,sign*3.6,1.9),(sign*3.6,1.9,sign*2.7,2.8)):
          vx,vy=xx-x,yy-y;l=math.hypot(vx,vy);nx=-vy/l*.10;ny=vx/l*.10
          poly([(x-nx,y-ny,z),(xx-nx,yy-ny,z),(xx+nx,yy+ny,z),(x+nx,y+ny,z)],shade(edge,1.4))
          beam(x+nx,y+ny,xx+nx,yy+ny,z,.36,shade(edge,.9))
          # parallel thin emission stripe
          poly([(x-nx*.15,y-ny*.15,z-.015),(xx-nx*.15,yy-ny*.15,z-.015),(xx+nx*.15,yy+ny*.15,z-.015),(x+nx*.15,y+ny*.15,z-.015)],shade(white),True)
      # overhead cross bar
      poly([(-2.7,2.80,z),(2.7,2.80,z),(2.7,2.60,z),(-2.7,2.60,z)],shade(edge,1.2))
      beam(-2.55,2.77,2.55,2.77,z,.10,shade(white),True)
      # industrial amber panel/light or cyan vertical office facade; dark tessellation
      for sign in (-1,1):
        x=sign*3.985
        for row in (0,1,2):
          yy=-2.2+row*1.6
          poly([(x,yy,z+.48),(x,yy+1.15,z+.48),(x,yy+1.15,z+3.46),(x,yy,z+3.46)],shade(wall,.62 if (row+k)%2 else 1.15))
          if row==1 or (k%3==0 and not warm):
            poly([(x-sign*.01,yy+.06,z+.75),(x-sign*.01,yy+.08,z+.75),(x-sign*.01,yy+.08,z+3.2),(x-sign*.01,yy+.06,z+3.2)],shade(accent,.9),True)
    # visible geometry depth sorted
    for z,pts,col,light in sorted(faces,key=lambda x:x[0],reverse=True):
      d.polygon(pts,fill=col)
      if light: ld.polygon(pts,fill=col)
    # soft colored lens bloom, restrained vignette
    glow=np.asarray(lights.filter(ImageFilter.GaussianBlur(radius=6)),dtype=np.float32)
    a=np.asarray(im,dtype=np.float32)
    a=np.clip(a*.97+glow*.42,0,255)*vig[:,:,None]
    return np.uint8(a).tobytes()
for s in (0,1):
 out=P/f'Cinematic-{"A" if s==0 else "B"}-60fps.mp4'
 proc=subprocess.Popen([str(FF),'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','60','-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',str(out)],stdin=subprocess.PIPE)
 for i in range(N):
  proc.stdin.write(scene(s,i/60))
  if i%90==0:print(s,i,flush=True)
 proc.stdin.close();assert proc.wait()==0
 print('done',out.name,out.stat().st_size,flush=True)
