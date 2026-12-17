# MASTER FORMULAS — quantum_nine_build

One master formula file for this subdirectory, combined 2026-12-15 at Brian's order. Every text/code/formula file in this subdirectory — loose and inside zip archives (nested included) — is reproduced verbatim below, exact duplicates included once with duplicate paths listed. Binary files are inventoried with size and SHA-256 (not embedded). Originals kept.

- Subdirectory: `quantum_nine_build`
- Loose files combined: 5 (7033 bytes)
- Total entries incl. inside archives: 8
- Unique contents embedded/inventoried: 8 (text 5, binary/other 3)
- Exact duplicates included once: 0

## Inventory (unique contents)

| Source | Bytes | SHA-256 | Kind |
|---|---:|---|---|
| `01_FORMULAS_TEXT.zip` | 159 | 76cc1ac44613ad5bbe0c7388d73f9ff36926de66b34b4593ec35369e9b2e2347 | binary |
| `01_FORMULAS_TEXT.zip!/list.txt` | 153 | 3697da00458474d943aec375d9ec0ce08e543d999cebd0e3fa8bd20f5548d4ba | text |
| `03_SCRIPTS_CODE.zip` | 3557 | 302945d88e3a357d8bb9652eff1f0f999eb8ed9c50acaebb515a0d9b212be983 | binary |
| `03_SCRIPTS_CODE.zip!/render.py` | 7551 | fa2129a194c1b8f077cddd72689ba9af20364d194de56f90f0f30b00cc572555 | text |
| `06_DATA.zip` | 1452 | d6be5bebfa6e62eddcb9722bbbb560a6d8c858ca417469424e2a4abb56ae70b9 | binary |
| `06_DATA.zip!/segments.json` | 2885 | 03d8b076e6feea779861b851258c6df0b1f4d7c5d1e2e166769e4d2ce19c2792 | text |
| `MANIFEST.json` | 1271 | d6f1f6a9c2ce0e1dab0455095e5bf1f00b74928c178df6812a05aa0129f326a5 | text |
| `README.md` | 594 | 183f85d614de343f51e779775eeadd74f6cf27818c25c63b967e776a68eb9927 | text |

## Combined text / code / formulas (verbatim)


### SOURCE: 01_FORMULAS_TEXT.zip!/list.txt

Bytes: 153  SHA-256: 3697da00458474d943aec375d9ec0ce08e543d999cebd0e3fa8bd20f5548d4ba

````text
file 'narr0.mp3'
file 'narr1.mp3'
file 'narr2.mp3'
file 'narr3.mp3'
file 'narr4.mp3'
file 'narr5.mp3'
file 'narr6.mp3'
file 'narr7.mp3'
file 'narr8.mp3'
````

### SOURCE: 03_SCRIPTS_CODE.zip!/render.py

Bytes: 7551  SHA-256: fa2129a194c1b8f077cddd72689ba9af20364d194de56f90f0f30b00cc572555

````text
import numpy as np, subprocess, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
B=os.path.expanduser('~/workspace/your_files/quantum_nine_build')
W,H,FPS=1280,720,24
def font(s): return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
F={s:font(s) for s in [20,24,28,34,42,54,64,72,96]}
def base(t):
 y=np.linspace(0,1,H)[:,None]; x=np.linspace(0,1,W)[None,:]
 r=np.broadcast_to((8+18*x+10*np.sin(t*.3+x*3)),(H,W)); g=np.broadcast_to((12+25*(1-y)),(H,W)); b=np.broadcast_to((35+55*(1-y)+20*x),(H,W))
 im=Image.fromarray(np.clip(np.dstack([r,g,b]),0,255).astype(np.uint8)); d=ImageDraw.Draw(im,'RGBA')
 for i in range(90):
  xx=(i*173+int(t*12*(1+i%3)))%W; yy=(i*97)%H; d.ellipse([xx,yy,xx+2,yy+2],fill=(180,220,255,120))
 return im,d
def txt(d,xy,s,f=34,c=(235,245,255),a='la'): d.text(xy,s,font=F[f],fill=c,anchor=a,stroke_width=2,stroke_fill=(0,10,25))
dirs=[(0,0),(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]
def walk(coin,steps=50,N=121):
 psi=np.zeros((N,N,9),complex); psi[N//2,N//2]=coin; out=[]; C=(2/9)*np.ones((9,9))-np.eye(9)
 for t in range(steps+1):
  out.append((np.abs(psi)**2).sum(2)); psi=psi@C.T; new=np.zeros_like(psi)
  for d,(dx,dy) in enumerate(dirs): new[:,:,d]=np.roll(psi[:,:,d],(dy,dx),(0,1))
  psi=new
 return out
P=walk(np.array([0]+[((-1)**d)/np.sqrt(8) for d in range(1,9)],complex))
durs=[float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{B}/narr{i}.mp3'])) for i in range(9)]
print(durs,sum(durs),flush=True)
proc=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','19','-preset','medium',f'{B}/video.mp4'],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
labels=['STAY','E','NE','N','NW','W','SW','S','SE']
stages=['C-BASE','QUANTUM 9','GLOBAL NETWORK','SATELLITE TELEMETRY','OMEGA MAX','DREADNAUGHT DEFENCE','XENON GALACTIC','TRON LEVEL']
for seg,dur in enumerate(durs):
 nf=int(round(dur*FPS))
 for fr in range(nf):
  p=fr/max(nf-1,1); t=fr/FPS; im,d=base(t+seg*10)
  if seg==0:
   cx,cy=640,360
   for k in range(9):
    a=t*.7+k*2*math.pi/9; r=210+25*math.sin(t*2+k); x,y=cx+r*math.cos(a),cy+r*.62*math.sin(a)
    d.line([cx,cy,x,y],fill=(80,200,255,90),width=2); d.ellipse([x-34,y-34,x+34,y+34],fill=(20,90,160,220),outline=(140,230,255),width=3); txt(d,(x,y),f'|{k}>',28,a='mm')
   d.ellipse([cx-70,cy-70,cx+70,cy+70],fill=(255,190,60,230),outline=(255,240,180),width=4)
   txt(d,(640,105),'QUANTUM NINE',96,(255,235,170),'mm'); txt(d,(640,620),'H9  -  U(9)  -  GROVER WALK  -  A62',34,a='mm')
  elif seg==1:
   txt(d,(70,60),'H9 - NINE BASIS STATES',54)
   amps=np.abs(np.sin(np.arange(9)*1.3+t*1.5)); amps/=np.sqrt((amps**2).sum())
   for k in range(9):
    x=120+k*125; h=min(400,max(10,900*amps[k]**2))
    d.rectangle([x,560-h,x+80,560],fill=(40,170,255,220),outline=(170,235,255),width=2)
    txt(d,(x+40,600),f'|{k}>',34,a='mm'); txt(d,(x+40,560-h-28),f'{amps[k]**2:.3f}',20,a='mm')
   txt(d,(640,150),'|psi> = SUM alpha_d |d>    SUM |alpha_d|^2 = 1',42,(255,235,170),'mm')
  elif seg==2:
   txt(d,(70,55),'9x9 HERMITIAN H  ->  U(t) in U(9)',54)
   for i in range(9):
    for j in range(9):
     v=.5+.5*math.sin(t*2+i*1.7-j*2.3); x,y=300+i*76,165+j*52
     d.rounded_rectangle([x,y,x+62,y+40],7,fill=(int(30+220*v),int(120+100*v),255,225))
   txt(d,(640,660),'i hbar d|psi>/dt = H|psi>   U+U = I9   error 8.54e-16',34,(255,235,170),'mm')
  elif seg==3:
   txt(d,(70,55),'NINE DIRECTIONS - SUM(dx,dy) = (0,0)',54); cx,cy=640,390
   for k,(dx,dy) in enumerate(dirs):
    x,y=cx+dx*300,cy-dy*210; pulse=1+.12*math.sin(t*4-k)
    d.line([cx,cy,x,y],fill=(90,210,255,160),width=5)
    d.ellipse([x-52*pulse,y-42*pulse,x+52*pulse,y+42*pulse],fill=(18,80,150,235),outline=(150,235,255),width=3)
    txt(d,(x,y-12),labels[k],28,a='mm'); txt(d,(x,y+20),f'|{k}>',20,a='mm')
  elif seg==4:
   txt(d,(60,50),'GROVER COIN  C9 = (2/9)J9 - I9',54)
   for i in range(9):
    for j in range(9):
     diag=i==j; x,y=190+i*72,150+j*50; c=(255,170,50) if diag else (35,150,240)
     d.rounded_rectangle([x,y,x+60,y+38],6,fill=c+(225,)); txt(d,(x+30,y+19),'-7/9' if diag else '+2/9',20,(10,20,40),'mm')
   txt(d,(960,240),'-0.777778',42,(255,210,120),'mm'); txt(d,(960,310),'+0.222222',42,a='mm')
   txt(d,(960,430),'eigenvalues',28,a='mm'); txt(d,(960,490),'+1  x1',42,(255,235,170),'mm'); txt(d,(960,550),'-1  x8',42,a='mm')
   txt(d,(640,665),'9! = 362,880 relabellings - invariant',34,a='mm')
  elif seg==5:
   step=min(50,int(p*50)); txt(d,(60,45),f'QUANTUM WALK RUNNING - t = {step}',54)
   crop=P[step][10:111,10:111]; norm=np.sqrt(crop/crop.max())
   heat=np.zeros((101,101,3),np.uint8); heat[...,0]=(255*norm**2).astype(np.uint8); heat[...,1]=(200*norm).astype(np.uint8); heat[...,2]=(255*(1-norm*.4)).astype(np.uint8)
   im.paste(Image.fromarray(heat).resize((560,560),Image.NEAREST),(90,120)); d=ImageDraw.Draw(im,'RGBA')
   d.rectangle([90,120,650,680],outline=(150,235,255),width=3)
   txt(d,(920,190),'ballistic',42,(255,235,170),'mm'); txt(d,(920,250),'sigma ~ t',54,a='mm')
   txt(d,(920,370),'classical',42,a='mm'); txt(d,(920,430),'sigma ~ sqrt(t)',54,a='mm')
   txt(d,(920,560),'SUM P conserved',34,a='mm'); txt(d,(920,610),'3.442e-15',42,(140,255,190),'mm')
  elif seg==6:
   txt(d,(60,45),'BENCHMARKS - RECOMPUTED EXACT',54)
   series=[(0.387587,(80,210,255)),(0.556477,(255,200,80)),(0.657898,(140,255,170))]
   d.line([150,600,760,600],fill=(200,230,255),width=3); d.line([150,600,150,170],fill=(200,230,255),width=3)
   for slope,c in series:
    pts=[(150+610*(tt/50)*p,600-400*(slope*tt/33)*p) for tt in range(51)]
    d.line(pts,fill=c,width=6); txt(d,(790,600-400*slope*50/33),f'{slope:.6f}',34,c,'lm')
   txt(d,(455,650),'t = 1..50    sigma (cells)',28,a='mm')
   txt(d,(640,125),'21x21 torus:  C9 / C4 = 1.77x',42,(255,235,170),'mm')
   txt(d,(640,690),'classical sigma = 1.154701 sqrt(t)',28,a='mm')
  elif seg==7:
   txt(d,(60,45),'C-BASE OMEGA MAX',64); cx,cy=640,390
   for k in range(7):
    yy=cy-210+k*70; d.ellipse([cx-430,yy,cx+430,yy+150],outline=(70,170,240,150),width=2)
   for k in range(9):
    xx=cx-430+k*108+int(30*math.sin(t+k)); d.line([xx,cy-230,xx,cy+230],fill=(70,170,240,90),width=2)
   d.line([cx-470,cy,cx+470,cy],fill=(255,210,90),width=5); txt(d,(cx,cy-250),'0 DEGREE EQUATOR ANCHOR',28,(255,235,170),'mm')
   for k,(port,name) in enumerate([('3000','CORE TERMINAL'),('3001','TELEMETRY'),('3002','MESH ROUTING'),('8000','C-BEAM CORE')]):
    x=175+k*310; y=600+12*math.sin(t*3+k)
    d.rounded_rectangle([x-130,y-48,x+130,y+48],16,fill=(15,70,130,240),outline=(140,230,255),width=3)
    txt(d,(x,y-18),port,42,(255,235,170),'mm'); txt(d,(x,y+24),name,20,a='mm')
  else:
   txt(d,(640,65),'THE PROGRESSION',54,a='mm')
   for k,s in enumerate(stages):
    x=95+k*140; y=560-k*52; lit=p*8>k; c=(255,190,60) if lit else (45,90,140)
    d.rounded_rectangle([x-62,y-38,x+62,y+38],12,fill=c+(235,),outline=(220,245,255),width=2)
    words=s.split(); col=(10,20,40) if lit else (220,240,255)
    txt(d,(x,y-12 if len(words)>1 else y),words[0],20,col,'mm')
    if len(words)>1: txt(d,(x,y+16),' '.join(words[1:]),20,col,'mm')
    if k<7: d.line([x+62,y,x+78,y-52],fill=(160,225,255),width=4)
   txt(d,(640,640),'Quantum nine not physically reached yet - Tron Level: goal, not held',28,(255,235,170),'mm')
   txt(d,(640,690),'Design: Brian Joseph Durgin',28,a='mm')
  pass
  proc.stdin.write(np.asarray(im).tobytes())
proc.stdin.close(); proc.wait(); print('done')
````

### SOURCE: 06_DATA.zip!/segments.json

Bytes: 2885  SHA-256: 03d8b076e6feea779861b851258c6df0b1f4d7c5d1e2e166769e4d2ce19c2792

````text
[
"Quantum Nine. Brian Durgin's nine dimensional quantum architecture, checked on paper and filed as Addendum A sixty two. Nine basis states, one through the mathematics, and an honest line at the end about what is built and what is still ahead.",
"First, the space itself. H nine is spanned by nine orthonormal basis states, zero through eight. A state is a sum of nine complex amplitudes, and the Born rule holds them together: the squared amplitudes sum to exactly one. That is probability, conserved from the first line.",
"Time evolution runs through a nine by nine Hermitian Hamiltonian. The Schroedinger equation turns it into a unitary operator in U nine, so the norm never leaks. In the check, unitarity held to eight point five four times ten to the minus sixteen.",
"Now the walk. Nine directions: stay at the origin, then east, northeast, north, northwest, west, southwest, south, and southeast. Eight Moore neighbours plus stay. The nine displacement vectors sum to exactly zero, zero. Directional balance, built in.",
"The coin is Grover diffusion. C nine equals two ninths J nine minus I nine. Diagonal entries minus seven ninths, minus zero point seven seven seven seven seven eight. Off diagonal, plus two ninths. Eigenvalues plus one once, and minus one eight times. Unitary exactly, and invariant under all three hundred sixty two thousand, eight hundred eighty relabellings.",
"Here is the walk actually running. Coin, conditional shift, iterate, measure. Watch the probability wavefront: interference builds rings and cancels between them. This spreads ballistically, sigma proportional to t, while a classical walk only spreads as the square root of t. Probability conserved to three point four four two times ten to the minus fifteen.",
"The benchmarks, recomputed exact. Grover uniform slope zero point three eight seven five eight seven. Parity east west, zero point five five six four seven seven. Alt ring, zero point six five seven eight nine eight. On the twenty one by twenty one torus, C nine spreads one point seven seven times faster than the four direction walk. Classical reference: one point one five four seven zero one times the square root of t.",
"C base Omega Max carries it into a network design. Port three thousand, core terminal. Three thousand one, telemetry. Three thousand two, mesh routing. Eight thousand, C beam core. A global telemetry grid anchored on the zero degree equator. This is Brian's design, filed as architecture, separate from the two five five lattice transport.",
"The progression: C base, Quantum Nine, global network, satellite telemetry, Omega Max, Dreadnaught defence, Xenon Galactic, Tron Level. And the honest status, in Brian's own record: quantum nine is not physically reached yet, and Tron Level is the goal, not held. The mathematics passes. The hardware is the road ahead. Design by Brian Joseph Durgin."
]
````

### SOURCE: MANIFEST.json

Bytes: 1271  SHA-256: d6f1f6a9c2ce0e1dab0455095e5bf1f00b74928c178df6812a05aa0129f326a5

````text
{
 "directory": "quantum_nine_build",
 "date": "2026-12-14",
 "original_files": 3,
 "original_bytes": 10589,
 "symlinks_not_archived": [],
 "compacted_files": [
  {
   "file": "01_FORMULAS_TEXT.zip",
   "entries": 1,
   "bytes": 159,
   "sha256": "76cc1ac44613ad5bbe0c7388d73f9ff36926de66b34b4593ec35369e9b2e2347"
  },
  {
   "file": "03_SCRIPTS_CODE.zip",
   "entries": 1,
   "bytes": 3557,
   "sha256": "302945d88e3a357d8bb9652eff1f0f999eb8ed9c50acaebb515a0d9b212be983"
  },
  {
   "file": "06_DATA.zip",
   "entries": 1,
   "bytes": 1452,
   "sha256": "d6be5bebfa6e62eddcb9722bbbb560a6d8c858ca417469424e2a4abb56ae70b9"
  }
 ],
 "entries": [
  {
   "path": "list.txt",
   "type": "01_FORMULAS_TEXT",
   "bytes": 153,
   "sha256": "3697da00458474d943aec375d9ec0ce08e543d999cebd0e3fa8bd20f5548d4ba"
  },
  {
   "path": "render.py",
   "type": "03_SCRIPTS_CODE",
   "bytes": 7551,
   "sha256": "fa2129a194c1b8f077cddd72689ba9af20364d194de56f90f0f30b00cc572555"
  },
  {
   "path": "segments.json",
   "type": "06_DATA",
   "bytes": 2885,
   "sha256": "03d8b076e6feea779861b851258c6df0b1f4d7c5d1e2e166769e4d2ce19c2792"
  }
 ],
 "media_removed_2026_12_15": "Videos/posts/thumbnails/captions/images/sheets/audio permanently removed per Brian order; formula/code/text kept."
}
````

### SOURCE: README.md

Bytes: 594  SHA-256: 183f85d614de343f51e779775eeadd74f6cf27818c25c63b967e776a68eb9927

````text
# quantum_nine_build — compacted 2026-12-14

One file per type. Originals preserved verbatim inside the type archives; MANIFEST.json carries SHA-256 for every original file and every archive. Verify: unzip an archive and hash its entries against MANIFEST.json. Archives are read-only (hardened); chmod +w to change.

Original files: 27 (27978185 bytes)
- 01_FORMULAS_TEXT.zip: 1 files
- 02_MOVIES.zip: 1 files
- 03_SCRIPTS_CODE.zip: 1 files
- 04_IMAGES_SHEETS.zip: 13 files
- 05_AUDIO.zip: 10 files
- 06_DATA.zip: 1 files

Designed by Brian Joseph Durgin. Code/checking by Muse under orders.
````
