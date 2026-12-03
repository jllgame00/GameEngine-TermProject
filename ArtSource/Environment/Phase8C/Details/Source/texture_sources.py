from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import struct

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter

WORK = Path(__file__).resolve().parents[1]
ROOT = next(parent for parent in WORK.parents if (parent/"RecordShop.uproject").is_file())
TILES = ['walnut','oak','endgrain','brass','iron','ivory','linen','bristle','amber','steel','kraft','darkwood','stocklabel','rubber','teal','carelabel']
N = 256
P = 8
u,v = np.meshgrid(np.arange(N)/N,np.arange(N)/N)
rng=np.random.default_rng(20261203)


def field(scale):
    x=gaussian_filter(rng.normal(size=u.shape),scale,mode='wrap')
    return x/max(.0001,x.std())


def fonts():
    data=(ROOT/'Content/RecordShop/UI/Fonts/NanumGothic.uasset').read_bytes()
    for i in range(0,len(data)-100):
        if data[i:i+4]!=b'\0\1\0\0':continue
        count=int.from_bytes(data[i+4:i+6],'big')
        if not 4<count<50:continue
        rg=[struct.unpack_from('>4sIII',data,i+12+16*j) for j in range(count)]
        if {b'glyf',b'head',b'cmap'}.issubset(a[0] for a in rg):
            return data[i:i+max(o+s for _,_,o,s in rg)]
    raise RuntimeError('Project NanumGothic FontFace SFNT missing')


def wood(name):
    drift=.085*np.sin(2*np.pi*(.83*u+.12))+ .035*np.sin(2*np.pi*(1.7*u+.31))+.012*field(17)
    p=v+drift+.008*field((3,29))
    broad=np.sin(2*np.pi*(3.9*p+.29*np.sin(2*np.pi*1.15*p)))
    band=(.5+.5*np.cos(2*np.pi*(18*p+1.9*np.sin(2*np.pi*2.1*p))))**9
    fleck=np.clip(field((.68,6.2))-1.1,0,3.5)
    fine=field((.28,3.2));grain=.043*broad-.095*band-.065*fleck+.025*fine+.024*field((4,33))+.02*field(25)
    if name=='endgrain':
        r=np.sqrt((1.25*(u+.05))**2+(v-.25)**2)+.009*field(13)
        grain=.050*np.sin(15*r)-.090*(.5+.5*np.cos(148*r))**8+.025*field(1.2)
    color={'walnut':[112,75,51],'oak':[157,113,71],'darkwood':[77,51,36],'endgrain':[139,100,64]}[name]
    return np.array(color)[None,None,:]*(1+grain[:,:,None]), (.49 if name!='endgrain' else .58)+grain*.27, np.zeros_like(u),grain


def surface(name):
    if name in ('walnut','darkwood','oak','endgrain'):return wood(name)
    base,rough,metal={'brass':((145,118,67),.44,.86),'iron':((56,60,56),.53,.70),'ivory':((214,204,177),.78,0),
       'linen':((96,122,109),.93,0),'bristle':((56,50,43),.83,0),'amber':((92,54,30),.25,0),
       'steel':((137,140,128),.38,.84),'kraft':((175,145,100),.85,0),'stocklabel':((220,207,170),.83,0),
       'rubber':((46,45,40),.88,0),'teal':((67,95,88),.63,.08),'carelabel':((217,207,180),.78,0)}[name]
    n=.011*field(.6)+.015*field(12)
    if name in ('brass','steel','iron'): n+=.017*field((.45,10))+.008*field(3.1)
    if name=='linen': n+=.058*np.cos(2*np.pi*(u*91+.3*np.sin(v*61)))+.055*np.cos(2*np.pi*(v*77+.3*np.cos(u*43)))+.018*field(1.4)
    if name=='bristle':n+=.10*np.cos(2*np.pi*(u*79+.16*np.sin(v*12)))+.047*field((11,.4))
    if name in ('kraft','ivory','stocklabel','carelabel'):n+=.012*field((.6,3))
    return np.array(base)[None,None,:]*(1+n[:,:,None]),np.clip(rough+n*.25,.08,.99),np.full_like(u,metal),n


def imprint(tile,name,font):
    if name not in ('stocklabel','carelabel'):return
    d=ImageDraw.Draw(tile); ink=(64,69,58); f=lambda n:ImageFont.truetype(BytesIO(font),n)
    if name=='stocklabel':
        d.rounded_rectangle((15,54,241,200),radius=3,outline=ink,width=3)
        d.text((128,95),'재입고',anchor='mm',font=f(47),fill=ink,stroke_width=1)
        d.line((34,135,221,135),fill=ink,width=2);d.text((128,161),'12 IN  /  33 RPM',anchor='mm',font=f(19),fill=ink)
    else:
        d.line((23,46,234,46),fill=ink,width=3);d.text((128,86),'LP CARE',anchor='mm',font=f(37),fill=ink,stroke_width=1)
        d.text((128,147),'레코드 클리너',anchor='mm',font=f(24),fill=ink);d.line((23,182,234,182),fill=ink,width=3)


def paint():
    folder=WORK/'Textures'; folder.mkdir(exist_ok=True);font=fonts()
    atlases={m:Image.new('RGB',(4*N,4*N)) for m in ('Base','ORM','Normal')}
    for idx,name in enumerate(TILES):
        col,rough,metal,height=surface(name);dy,dx=np.gradient(gaussian_filter(height,.65));gain=.98 if name in ('linen','bristle') else .72
        nx,ny=-dx*gain,dy*gain;norm=np.sqrt(nx*nx+ny*ny+1)
        layers={'Base':np.uint8(np.clip(col,0,255)),'ORM':np.uint8(np.stack([np.ones_like(u),rough,metal],axis=-1)*255),
                'Normal':np.uint8(np.stack([.5+.5*nx/norm,.5+.5*ny/norm,.5+.5/norm],axis=-1)*255)}
        for key,pixels in layers.items():
            img=Image.fromarray(pixels)
            if key=='Base':imprint(img,name,font)
            cropped=np.asarray(img.resize((N-2*P,N-2*P),Image.Resampling.LANCZOS))
            atlases[key].paste(Image.fromarray(np.pad(cropped,((P,P),(P,P),(0,0)),mode='edge')),((idx%4)*N,(idx//4)*N))
    for key,bitmap in atlases.items():bitmap.save(folder/f'T_DetailSurfaces_{key}.png',compress_level=7)
    covers=ROOT/'ArtSource/Records/Covers'; expected={}
    for p in covers.glob('provenance*.json'):
        for rec in json.loads(p.read_text(encoding='utf8'))['records']:
            k=rec.get('record_id') or rec['id']; fn='T_'+k+'_Cover.png'
            expected[k]=rec['files'][fn]['sha256'] if 'files' in rec else rec['outputs']['png']['sha256'] if 'outputs' in rec else rec['sha256']
    sheet=Image.new('RGB',(2048,2048),(166,148,113)); proofs={}
    for i,(rid,digest) in enumerate(sorted(expected.items())):
        src=covers/f'T_{rid}_Cover.png';assert sha256(src.read_bytes()).hexdigest()==digest
        with Image.open(src) as im:
            assert im.size==(1024,1024); inner=np.asarray(im.convert('RGB').resize((496,496),Image.Resampling.LANCZOS))
        sheet.paste(Image.fromarray(np.pad(inner,((8,8),(8,8),(0,0)),mode='edge')),(i%4*512,i//4*512))
        proofs[rid]={'source':src.relative_to(ROOT).as_posix(),'sha256':digest,'atlas_col_row':[i%4,i//4]}
    assert len(proofs)==12;sheet.save(folder/'T_StockSleeves.png',compress_level=7)
    (WORK/'cover-provenance.json').write_text(json.dumps(proofs,indent=2),encoding='utf8')


if __name__=='__main__':paint()
