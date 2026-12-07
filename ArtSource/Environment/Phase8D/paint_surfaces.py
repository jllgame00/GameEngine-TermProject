"""Create repeatable surface maps for the storefront and textile additions."""
from pathlib import Path
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFont

out = Path(__file__).with_name("Export")
out.mkdir(exist_ok=True)
size = 1024
rng = np.random.default_rng(804)
y, x = np.mgrid[:size, :size] / size


def smooth(detail):
    src = (128+rng.normal(0,32,(detail,detail))).clip(0,255).astype("uint8")
    return (np.asarray(Image.fromarray(src).resize((size,size),Image.Resampling.BICUBIC)).astype(float)-128)/32


def color(name, field):
    Image.fromarray(np.rint(field).clip(0,255).astype("uint8")).save(out/f"{name}.png",optimize=True)


def surface(name, rgb, contrast, height=None):
    color(name, np.array(rgb) + contrast[:,:,None])
    if height is not None:
        dy, dx = np.gradient(height)
        vectors = np.stack((-dx,-dy,np.ones_like(dx)),axis=2)
        vectors /= np.linalg.norm(vectors,axis=2,keepdims=True)
        color(name+"_N",128+127*vectors)


grain = rng.normal(0,1,(size,size))
pore = smooth(128)
stipple = .46 * pore + .36 * grain + .36 * smooth(37)
surface("T_8D_TealPlaster",(72,101,92),1.5*smooth(5)+1.3*stipple,.17*stipple)
surface("T_8D_FacadeRender",(143,130,111),3.3*smooth(9)+2.8*stipple,.29*stipple)

row = (y*9).astype(int)
column = ((x*5+.5*(row%2))%5).astype(int)
shift_x = np.mod(x*5+.5*(row%2),1)
shift_y = np.mod(y*9,1)
edge = np.minimum(np.minimum(shift_x,1-shift_x)*2.2,np.minimum(shift_y,1-shift_y))
brick = np.clip((edge-.025)/.04,0,1)
tile_tone = rng.normal(0,7,(9,5))[row,column]
color("T_8D_FiredBrick",np.array((110,97,83))*(1-brick[:,:,None])+
      (np.array((130,79,66))+(tile_tone+4.6*smooth(35)+2*stipple)[:,:,None])*brick[:,:,None])
dy, dx = np.gradient(brick*.85 + stipple*.13)
norm = np.stack((-dx,-dy,np.ones_like(dy)),axis=2)
norm /= np.linalg.norm(norm,axis=2,keepdims=True)
color("T_8D_FiredBrick_N",128+127*norm)

row = (y*3).astype(int)
column = ((x*4+.5*(row%2))%4).astype(int)
u = np.mod(x*4+.5*(row%2),1)
v = np.mod(y*3,1)
edge = np.minimum(np.minimum(u,1-u),np.minimum(v,1-v))
stone = np.clip((edge-.005)/.021,0,1)
tone = rng.normal(0,5,(3,4))[row,column]
color("T_8D_Paving",np.array((87,82,73))*(1-stone[:,:,None])+
      (np.array((127,121,110))+(tone+3.5*stipple+3*smooth(18))[:,:,None])*stone[:,:,None])
surface("T_8D_Cushion",(83,104,92),stipple*3.2+np.cos(x*395*math.tau)*1.9+np.sin(y*385*math.tau)*1.5,
        .12*(np.cos(x*395*math.tau)+np.sin(y*385*math.tau))+.12*stipple)

stripe_edge = np.minimum(x,1-x)
seam = np.exp(-((np.mod(x*6,1)-.03)/.017)**2)
surface("T_8D_Awning",(106,56,47),2.5*smooth(19)+stipple*2.7-4*seam+3.0*np.cos(x*18*math.tau)+np.where(stripe_edge<.013,10,0))
flat_weave=(np.cos(x*240*math.tau)*1.7+np.sin(y*353*math.tau)*2.5+stipple*2.3)
edge=np.minimum(np.minimum(x,1-x)*.72,np.minimum(y,1-y))
palette=np.where((edge<.022)[:,:,None],(55,49,42),np.where((edge<.043)[:,:,None],(145,104,71),
                  np.where((edge<.058)[:,:,None],(86,83,63),(111,66,53))))
flecks=.6*np.sin((x*10+y*7)*math.tau)*np.sin((x*10-y*7)*math.tau)
color("T_8D_Rug",palette+(flat_weave+flecks+2.8*smooth(19))[:,:,None])
surface("T_8D_Mat",(65,56,41),flat_weave*1.4+np.where(edge<.025,-12,0))

press=Image.new("RGB",(512,512),(56,87,76))
draw=ImageDraw.Draw(press)
draw.rectangle((28,28,484,484),outline=(213,185,134),width=5)
draw.ellipse((126,128,386,388),fill=(38,53,47),outline=(203,163,104),width=4)
for radius in range(46,117,11):
    draw.ellipse((256-radius,258-radius,256+radius,258+radius),outline=(127,126,85),width=1)
draw.ellipse((222,224,290,292),fill=(185,115,77))
font=ImageFont.truetype("C:/Windows/Fonts/georgia.ttf",34)
draw.text((256,78),"LISTENING NOTES",font=font,anchor="mm",fill=(228,207,167))
draw.text((256,445),"RECORD SHOP",font=font.font_variant(size=20),anchor="mm",fill=(228,207,167))
press.save(out/"T_8D_ListeningPress.png",optimize=True)
