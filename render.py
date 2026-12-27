from PIL import Image, ImageDraw, ImageFont
import math, subprocess, random, wave, struct
from pathlib import Path
out=Path(__file__).parent
W,H=960,540; fps=24; duration=30
font='/usr/share/fonts/truetype/noto/NotoSansSinhala-Regular.ttf'
import os
if not os.path.exists(font): font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
f=ImageFont.truetype(font,30); title=ImageFont.truetype(font,42)
lines=['පුංචි හාවා සහ නරියා','අපි නිධානය සොයා යමු!','පාලම හරහා යමු.','අන්න! දිලිසෙන නිධානයක්!','හොඳම නිධානය අපේ මිත්‍රත්වයයි.']
def ellipse(d,x,y,rx,ry,c): d.ellipse((x-rx,y-ry,x+rx,y+ry),fill=c)
def animal(d,x,y,t,fox=False):
 c='#e68a43' if fox else '#f4e7d9'; bob=5*math.sin(t*9); y+=bob
 ellipse(d,x,y+50,45,10,'#315b42');
 if fox: d.polygon([(x-22,y+25),(x-85,y+10),(x-105,y-18),(x-60,y-10)],fill=c); d.polygon([(x-105,y-18),(x-85,y+10),(x-75,y-5)],fill='#fff0d7')
 for k in [-1,1]: ellipse(d,x+k*18,y+38+5*math.sin(t*9+k*2),13,14,c)
 ellipse(d,x,y+12,30,37,c); ellipse(d,x+5,y+17,18,24,'#fff2df')
 for k in [-1,1]:
  if fox: d.polygon([(x+k*12,y-48),(x+k*33,y-82),(x+k*39,y-35)],fill=c)
  else: ellipse(d,x+k*16,y-65,12,34,c); ellipse(d,x+k*16,y-65,5,24,'#e8a4aa')
 ellipse(d,x,y-28,39,34,c); ellipse(d,x+12,y-15,24,15,'#fff4e7')
 for k in [-1,1]: ellipse(d,x+k*13+5,y-32,4,6,'#24333a')
 ellipse(d,x+17,y-19,6,4,'#47343a'); d.arc((x+8,y-18,x+27,y-4),0,150,fill='#47343a',width=2)
random.seed(8); trees=[(random.randrange(0,1200),random.randrange(80,180),random.randrange(40,85)) for _ in range(22)]
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-c:v','libx264','-preset','fast','-crf','21','-pix_fmt','yuv420p',str(out/'silent.mp4')],stdin=subprocess.PIPE)
for i in range(duration*fps):
 t=i/fps; scene=min(4,int(t/6)); u=t%6; im=Image.new('RGB',(W,H),'#bce4d5'); d=ImageDraw.Draw(im)
 for yy in range(320): d.line((0,yy,W,yy),fill=(int(185-yy*.18),int(224-yy*.10),int(213-yy*.12)))
 ellipse(d,760,85,48,48,'#fff0a8')
 for j in range(7): ellipse(d,j*190-40,320,190,135,'#80b99a')
 for x,y,r in trees:
  xx=(x-t*8)%1200-100; d.rectangle((xx-9,y,xx+9,365),fill='#527d61'); ellipse(d,xx,y,r,r,'#468e72'); ellipse(d,xx-20,y-15,r*.65,r*.65,'#63a985')
 d.rectangle((0,340,W,H),fill='#71a85e'); d.polygon([(0,435),(960,360),(960,485),(0,510)],fill='#d8bd82')
 if scene==2:
  d.polygon([(390,340),(570,340),(700,540),(280,540)],fill='#61b7c9'); d.rounded_rectangle((270,378,690,445),radius=12,fill='#a66c43');
  for x in range(280,690,25): d.line((x,380,x,443),fill='#754e37',width=3)
 if scene>=3:
  for j in range(12):
   a=j*math.pi/6+t; rr=50+12*math.sin(t*3+j); ellipse(d,735+rr*math.cos(a),370+rr*math.sin(a),3,3,'#fff5a0')
  d.rounded_rectangle((700,365,775,415),radius=8,fill='#80502e',outline='#f5cb65',width=5); d.rectangle((731,380,744,398),fill='#f5cb65')
 x=120+u*(65 if scene in [1,2] else 35) if scene<3 else 450+min(u,3)*35
 animal(d,x+100,365,t,True); animal(d,x,380,t)
 for j in range(12):
  xx=(j*97+20)%W; yy=475+(j*13)%40; ellipse(d,xx,yy,3,3,'#f6dc83')
 d.rounded_rectangle((65,465,895,530),radius=18,fill='#213b38'); d.text((480,497),lines[scene],font=f,anchor='mm',fill='white')
 if i==0: im.save(out/'cartoon_preview.png')
 p.stdin.write(im.tobytes())
p.stdin.close(); assert p.wait()==0
# original simple synthesized instrumental soundtrack
rate=22050
with wave.open(str(out/'music.wav'),'w') as w:
 w.setparams((1,2,rate,0,'NONE','not compressed')); buf=bytearray(); notes=[261.63,329.63,392,440,392,329.63,293.66,349.23]
 for i in range(rate*duration):
  t=i/rate; q=t%0.5; n=notes[int(t*2)%len(notes)]; env=min(1,q*35)*math.exp(-q*5); v=.12*env*(math.sin(2*math.pi*n*t)+.3*math.sin(4*math.pi*n*t))+.035*math.sin(2*math.pi*130.815*t); buf.extend(struct.pack('<h',int(v*32767)))
 w.writeframes(buf)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',str(out/'silent.mp4'),'-i',str(out/'music.wav'),'-c:v','copy','-c:a','aac','-movflags','+faststart','-shortest',str(out/'cartoon_sample.mp4')],check=True)
(out/'silent.mp4').unlink(); (out/'music.wav').unlink()
