"""Finish samples for the project-owned walnut and catalogue jackets. No network dependencies."""
from pathlib import Path
import json
import math

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

work = Path(__file__).resolve().parent
root = next(parent for parent in work.parents if (parent/"RecordShop.uproject").is_file())
out = work / "Sources/Textures"
out.mkdir(parents=True, exist_ok=True)
N = 2048
rng = np.random.default_rng(40826)

def noise(nx, ny):
    src = rng.normal(size=(ny, nx)).astype("float32")
    return cv2.resize(src, (N,N), interpolation=cv2.INTER_CUBIC)

source = Image.open(work/"Reference/T_bar_shelf_tile_bar_shelf_tile_BaseColor.tga").convert("RGB").resize((N,N),Image.Resampling.LANCZOS)
photo = np.array(source,dtype="float32")
y,x = np.mgrid[0:N,0:N].astype("float32") / N
# A flat-sawn plank cuts across growth rings, while separate pore bands follow the grain.
wander = .034*np.sin(x*5.6+1.8) + .017*np.sin(x*11.8+1.2) + .007*noise(5,3)
radial = np.sqrt((y-.52-wander)**2+(.28+.13*np.cos(x*5.2+.2)+.025*np.cos(x*11.5-.1))**2)
phase = 56*radial + .23*noise(6,24)+.055*noise(35,200)+.03*np.sin(270*y)
ring = np.cos(phase*math.tau)
late = np.exp(-((ring+1.0)/.48)**2)
micro = noise(90,830)
pore = np.maximum(0, noise(135,1360)-.68)
photo_l = np.mean(photo,axis=2)
photo_l = (photo_l-photo_l.mean())/(photo_l.std()+1)
tone = .25*photo_l + .27*noise(5,16)+.16*noise(11,190)+.05*micro-.72*late-.22*pore
base = np.stack((105+22*tone,70+16*tone,45+12*tone),axis=2)
base += np.stack((.27*(photo[:,:,0]-photo[:,:,0].mean()),.24*(photo[:,:,1]-photo[:,:,1].mean()),.21*(photo[:,:,2]-photo[:,:,2].mean())),axis=2)
def save(name, arr):
    Image.fromarray(np.clip(arr,0,255).astype("uint8")).save(out/(name+".png"), optimize=True)
save("T_8C_Walnut",base)
height = .22*photo_l+.10*micro-.16*late-.31*pore
gy,gx = np.gradient(height)
norm = np.stack((-.58*gx, .58*gy, np.ones_like(gx)),axis=2)
norm /= np.linalg.norm(norm,axis=2,keepdims=True)
save("T_8C_Walnut_N",128+127*norm)
rough=np.clip(133+9*tone+7*pore,87,170)
save("T_8C_Walnut_R",rough)

# A 4 × 4 print sheet. Top three bands are untouched catalogue art with duplicate gutters.
C=512
P=2048
atlas=Image.new("RGB",(P,P),(183,159,119))
for i in range(12):
    art=Image.open(root/f"ArtSource/Records/Covers/T_RS{i+1:03}_Cover.png").convert("RGB").resize((C-12,C-12), Image.Resampling.LANCZOS)
    padded=np.pad(np.asarray(art),((6,6),(6,6),(0,0)),mode="edge")
    atlas.paste(Image.fromarray(padded),((i%4)*C,(i//4)*C))
d=ImageDraw.Draw(atlas)
face="C:/Windows/Fonts/malgunbd.ttf"
plain="C:/Windows/Fonts/malgun.ttf"
head=ImageFont.truetype(face,65)
roman=ImageFont.truetype(plain,22)
small=ImageFont.truetype(plain,19)
colors=[(195,178,134),(164,112,88),(109,141,133),(152,148,125)]
names=[("재즈","JAZZ"),("전자음악","ELECTRONIC"),("포크","FOLK"),("클래식","CLASSICAL")]
for i,(hangul,english) in enumerate(names):
    x0=i*C;y0=3*C
    d.rectangle((x0,y0,x0+C-1,y0+240),fill=(217,202,164))
    d.line((x0+22,y0+24,x0+C-22,y0+24),fill=colors[i],width=9)
    d.text((x0+C//2,y0+85),hangul,font=head,fill=(61,52,41),anchor="mm")
    d.text((x0+C//2,y0+153),english,font=roman,fill=(75,64,47),anchor="mm",stroke_width=0)
    d.line((x0+36,y0+183,x0+C-36,y0+183),fill=(132,115,83),width=2)
    d.rectangle((x0,y0+240,x0+C-1,y0+C-1),fill=colors[i])
# Sixteen distinct edge strips, printed paper or uncoated cardboard. Atlas UV assignment is explicit per sleeve.
spines=[(218,209,177),(118,146,142),(171,111,83),(65,72,82),(167,150,119),(102,116,105),(159,105,94),(194,174,133),(103,119,133),(145,115,105),(198,193,171),(143,148,118),(100,91,89),(196,162,114),(108,105,88),(137,129,125)]
for j,col in enumerate(spines):
    x0=(j%4)*512;y0=3*C+244+(j//4)*65
    d.rectangle((x0,y0,x0+511,y0+63),fill=col)
    ink=tuple(max(30,v-65) for v in col)
    d.line((x0+2,y0+8,x0+510,y0+8),fill=tuple(min(248,v+20) for v in col),width=2)
    d.text((x0+32,y0+33),f"RS  ·  {j%12+1:03}     33⅓     STEREO",font=small,anchor="lm",fill=ink)
atlas.save(out/"T_8C_CataloguePrint.png", optimize=True)
print("Walnut and catalogue print sheet",out)
