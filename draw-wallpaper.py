#!/usr/bin/env python3
"""Draws the wallpaper of a style: draw-wallpaper.py <out.png> [style] [--clean]

Needs numpy, pycairo and Pillow. --clean leaves out grain and scanlines, which
video streaming compresses badly.
"""
import sys, math, random
import numpy as np, cairo
from PIL import Image, ImageFilter
W,H=3840,2160; random.seed(7); rng=np.random.default_rng(7)
import json,os
ST=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'styles.json')))[sys.argv[2]] if len(sys.argv)>2 and sys.argv[2][0]!='-' else {}
CLEAN='--clean' in sys.argv
M=ST.get('wall',{}); VIG=ST.get('vig',.36)
hx=lambda s: np.array([int(M.get(s,s)[i:i+2],16) for i in (1,3,5)],float)
def noise(cells,seed,blur=0):
    r=np.random.default_rng(seed); out=np.zeros((H,W)); amp=1; tot=0
    for o in range(5):
        n=r.random((max(2,int(cells*H/W*2**o))+1,cells*2**o+1))
        im=Image.fromarray((n*255).astype('uint8')).resize((W,H),Image.BICUBIC)
        out+=np.asarray(im,float)/255*amp; tot+=amp; amp*=.5
    return out/tot
y=np.linspace(0,1,H)[:,None]; x=np.linspace(0,1,W)[None,:]
# --- sky
stops=[(0,'#0E1420'),(.25,'#131A2B'),(.5,'#1D2544'),(.68,'#2C3263'),(.80,'#4E4F8A'),(.88,'#7F7FB4'),(1,'#7F7FB4')]
sky=np.stack([np.interp(y[:,0],[s[0] for s in stops],[hx(s[1])[c] for s in stops]) for c in range(3)],-1)[:,None,:].repeat(W,1)
cl=noise(3,3); cl=np.clip((cl-.47)*4,0,1)*np.clip(y*1.5,0,1)
sky=sky*(1-.38*cl[...,None])+hx('#0E1322')*.38*cl[...,None]
# disc near the horizon
cx,cy,R=.335*W,.665*H,250
d=np.hypot(x*W-cx,y*H-cy)
sky+=(np.exp(-(d/820)**2)*.30)[...,None]*(hx('#8FA6DC')-sky)
disc=np.clip((R-d)/3,0,1)*np.clip(1.05-(y*H-cy+R)/(2*R)*.55,0,1)
sky+=(disc*.80)[...,None]*(hx('#CFE6F4')-sky)
# --- silhouettes
def layer():
    s=cairo.ImageSurface(cairo.FORMAT_A8,W,H); c=cairo.Context(s); c.set_source_rgba(0,0,0,1); c.set_line_cap(cairo.LINE_CAP_ROUND); return s,c
def arr(s): s.flush(); return np.ndarray((H,s.get_stride()),np.uint8,s.get_data())[:,:W].astype(float)/255
def wire(c,a,b,sag,w):
    c.set_line_width(w); mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2+sag*2
    c.move_to(*a); c.curve_to(a[0]+(mx-a[0])*2/3,a[1]+(my-a[1])*2/3,b[0]+(mx-b[0])*2/3,b[1]+(my-b[1])*2/3,*b); c.stroke()
def pole(c,px,top,base,k,arms=3,cans=True):
    """utility pole; returns the points where wires attach"""
    c.move_to(px-17*k,top); c.line_to(px+17*k,top); c.line_to(px+27*k,base); c.line_to(px-27*k,base); c.fill()
    pts=[]
    for i in range(arms):
        ay=top+(60+150*i)*k; half=(330-45*i)*k
        c.rectangle(px-half,ay,2*half,19*k); c.fill()
        c.set_line_width(9*k); c.move_to(px-half*.55,ay+10*k); c.line_to(px,ay+105*k); c.line_to(px+half*.55,ay+10*k); c.stroke()
        for f in (-.94,-.6,.6,.94):
            ix=px+half*f; c.rectangle(ix-6*k,ay-34*k,12*k,36*k); c.fill()
            for q in range(3): c.rectangle(ix-13*k,ay-32*k+q*10*k,26*k,6*k); c.fill()
            pts.append((ix,ay-34*k))
    low=top+(60+150*arms)*k
    if cans:
        for s in (-1,1):
            bx=px+s*88*k; c.rectangle(bx-48*k,low+40*k,96*k,165*k); c.fill()
            c.save(); c.translate(bx,low+40*k); c.scale(1,.28); c.arc(0,0,48*k,0,7); c.restore(); c.fill()
            for q in range(5): c.rectangle(bx-55*k,low+(66+q*27)*k,110*k,7*k); c.fill()
            c.rectangle(bx-22*k,low+8*k,9*k,32*k); c.rectangle(bx+13*k,low+8*k,9*k,32*k); c.fill()
            c.rectangle(min(px,bx),low+95*k,abs(bx-px),12*k); c.fill()
        c.rectangle(px+20*k,low+330*k,74*k,120*k); c.fill()
    yy=low+260*k; s=1
    while yy<base-60*k:
        c.rectangle(px+(20*k if s>0 else -52*k),yy,32*k,7*k); c.fill(); s=-s; yy+=46*k
    tele=[(px-30*k,low+250*k),(px+30*k,low+275*k),(px-30*k,low+300*k)]
    return pts,tele
def roofs(c,y0,lo,hi,hmax,seed,ant=True):
    r=random.Random(seed); px=-40; wins=[]
    while px<W+60:
        w=r.randint(lo,hi); h=r.randint(int(hmax*.3),hmax); t=y0-h
        if r.random()<.55:
            c.move_to(px-14,t+h*.0+40); c.line_to(px+w*.5,t-w*.13); c.line_to(px+w+14,t+40); c.line_to(px+w+14,H); c.line_to(px-14,H); c.fill()
        else: c.rectangle(px,t,w,H-t); c.fill()
        if ant and r.random()<.6:
            ax=px+w*r.uniform(.2,.8); ah=r.randint(70,150); c.set_line_width(5); c.move_to(ax,t+20); c.line_to(ax,t-ah); c.stroke(); c.set_line_width(3)
            for q in range(4): c.move_to(ax-34+q*5,t-ah+8+q*17); c.line_to(ax+34-q*5,t-ah+8+q*17); c.stroke()
        for _ in range(r.randint(0,2)):
            if h>90: wins.append((px+r.uniform(.15,.75)*w,t+r.uniform(60,max(61,h*.8))))
        px+=w+r.randint(-10,30)
    return wins
red=noise(22,11); red=np.clip((red-.56)*16,0,1)      # blotches in the shadows
red2=noise(50,12); red=np.clip(red*(.75+.5*red2),0,1)
img=sky
def put(mask,base,blot,k):
    global img
    col=hx(base)*(1-k*red[...,None])+hx(blot)*k*red[...,None]
    img=img*(1-mask[...,None])+col*mask[...,None]
# far roofs
s,c=layer(); roofs(c,.872*H,120,300,120,21,False); put(arr(s),'#2A2F57','#4A2A55',.45)
# far poles
s,c=layer(); far=[pole(c,.085*W,.600*H,H,.30,3,False),pole(c,.215*W,.500*H,H,.46,3,True)]; put(arr(s),'#1A2040','#4A2A55',.45)
# main pole and wires
PX=.735*W; s,c=layer(); near=pole(c,PX,.125*H,H,1.18,3,True); put(arr(s),'#070910','#6E2040',.8)
s,c=layer()
for i,a in enumerate(near[0]):
    wire(c,a,far[1][0][i],150+(i*37)%70,5.0)
    wire(c,a,(W+200,a[1]-330+(i%4)*70+(i//4)*60),95+(i*23)%50,6.2)
    wire(c,far[1][0][i],far[0][0][i],42+(i*11)%18,2.8)
    wire(c,far[0][0][i],(-80,far[0][0][i][1]+25+(i%4)*5),16,1.9)
for i,a in enumerate(near[1]):
    wire(c,a,far[1][1][i],230+i*38,8-i); wire(c,a,(W+200,a[1]-150+i*55),130+i*25,9-i)
    wire(c,far[1][1][i],far[0][1][i],60,3.4); wire(c,far[0][1][i],(-80,far[0][1][i][1]+20),20,2.4)
wire(c,(-50,.16*H),(near[0][0][0],near[0][0][1]),240,4.5); wire(c,(-50,.22*H),near[0][4],270,4.5)
wire(c,near[0][3],(W+100,.50*H),60,4.5); wire(c,(PX+60,near[1][0][1]+330),(W+100,.83*H),70,5)
put(arr(s),'#070910','#4A2036',0)
# near roofs
s,c=layer(); wins=roofs(c,.935*H,260,560,170,5); put(arr(s),'#090C14','#56203A',.7)
for wx,wy in wins[::2]:
    X,Y=int(wx),int(wy)
    if 0<X<W-60 and Y<H-70:
        g=np.exp(-(((np.arange(W)-X-18)/90)**2))[None,:]*np.exp(-(((np.arange(H)-Y-22)/90)**2))[:,None]
        img+=(g*.16)[...,None]*(hx('#9AD4EA')-img); img[Y:Y+44,X:X+36]=hx('#9AD4EA')*.82; img[Y:Y+44,X+16:X+20]=hx('#090C14'); img[Y+20:Y+24,X:X+36]=hx('#090C14')
# --- glitches
img=np.clip(img,0,255).astype(np.float32); G=np.random.default_rng(31)
def shift(ch,dx):  # shifts a channel row by row, dx has H values
    ix=(np.arange(W)[None,:]-np.rint(dx).astype(int)[:,None])%W; return np.take_along_axis(ch,ix,1)
# row jitter: slight everywhere, stronger in the broken zones
zones=[(.145,.020,34),(.318,.036,70),(.455,.012,120),(.600,.030,46),(.742,.016,150),(.895,.022,60)]
yy=np.arange(H)/H; rows=np.arange(H)//4
jit=(G.normal(0,1,H//4+1))[rows]*1.6; amp=np.zeros(H)
for c,w_,a in zones: amp+=a*np.exp(-((yy-c)/w_)**2)
base=jit+amp*.16*(G.normal(0,1,H//4+1))[rows]
# torn bands
split=np.full(H,9.0)+amp*.22
for _ in range(17):
    c,w_,a=zones[G.integers(len(zones))]; y0=int((c+G.normal(0,w_*.8))*H); h=int(G.choice([8,12,20,36,64])); d=G.normal(0,a*1.25)
    base[max(0,y0):y0+h]+=d; split[max(0,y0):y0+h]+=abs(d)*.22+8
split*=(.42 if ST.get('light') else 1)
for c in range(3): img[...,c]=shift(img[...,c],base+(split,0,-split)[c] if c!=1 else base)
# radial aberration
def zoom(ch,k):
    xs=np.clip((np.arange(W)-W/2)/k+W/2,0,W-1); ys=np.clip((np.arange(H)-H/2)/k+H/2,0,H-1)
    return ch[np.rint(ys).astype(int)][:,np.rint(xs).astype(int)]
img[...,0]=zoom(img[...,0],1.0065); img[...,2]=zoom(img[...,2],.9935) if False else zoom(img[...,2],1.0)
img[...,1]=zoom(img[...,1],1.0030)
# misplaced compression blocks
for _ in range(52):
    bw,bh=int(G.choice([64,128,192,320])),int(G.choice([16,32,32,64])); c,w_,a=zones[G.integers(len(zones))]
    X=int(np.clip(G.normal(.70,.20),0,.93)*W)//32*32; Y=int(np.clip(c+G.normal(0,w_*1.4),.05,.95)*H)//16*16
    X=min(X,W-bw); Y=min(Y,H-bh); sx=int(np.clip(X+G.integers(-9,10)*32,0,W-bw)); sy=int(np.clip(Y+G.integers(-3,4)*16,0,H-bh))
    b=img[sy:sy+bh,sx:sx+bw].copy(); t=G.random()
    if t<.16: b=b.mean((0,1),keepdims=True)*np.ones_like(b)
    elif t<.30: b=b*np.array([.80,1.10,1.16])+np.array([0,4,7])
    elif t<.40: b=b*np.array([1.35,.75,.92])+np.array([14,0,5])
    img[Y:Y+bh,X:X+bw]=b
# tape noise bands
for c,h,k in ((.742,10,.55),(.318,5,.35),(.895,7,.45)):
    y0=int(c*H); n=np.repeat(G.random((h,W//24+1)),24,1)[:,:W].repeat(4,0); z=(n>.80)*k*G.random(n.shape[0])[:,None]
    img[y0:y0+n.shape[0]]+=z[...,None]*(np.array([190,225,245])-img[y0:y0+n.shape[0]])
# scanlines, vignette, grain
if not CLEAN: img[(np.arange(H)//3)%2==0]*=(.95 if ST.get('light') else .90)
v=1-VIG*np.clip(np.hypot((x-.5)*1.15,(y-.52))*1.35-.35,0,1); img*=v[...,None]
if not CLEAN: img+=G.normal(0,3.0,(H//2,W//2)).repeat(2,0).repeat(2,1)[...,None]
Image.fromarray(np.clip(img,0,255).astype('uint8')).save(sys.argv[1])
