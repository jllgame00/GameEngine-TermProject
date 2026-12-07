"""Measure painted UMG controls at native resolution when PIE returns an empty cached FGeometry."""
from pathlib import Path
import hashlib,json,sys
sys.path=[entry for entry in sys.path if Path(entry).resolve()!=Path(__file__).resolve().parent]
import numpy as np
from PIL import Image
from scipy import ndimage

folder=Path(sys.argv[1]).resolve();record=json.loads((folder/'result.json').read_text(encoding='utf8'));width,height=record['actual_viewport']
data={'size':[width,height],'complete':False,'pass':False,'controls':{},'sha256':{},'coordinate_convention':'inclusive pixel rectangles, top-left origin'}

def source(path):
    with Image.open(path) as img:
        assert img.size==(width,height); pixels=np.array(img.convert('RGB'))
    with path.open('rb') as f:data['sha256'][path.name]=hashlib.file_digest(f,'sha256').hexdigest()
    return pixels

def largest_component(pixels,rgb,tolerance,roi):
    x0,y0,x1,y1=roi;part=pixels[y0:y1,x0:x1].astype(np.int16)
    mask=np.max(abs(part-np.array(rgb,dtype=np.int16)),axis=2)<=tolerance
    ids,count=ndimage.label(mask);sizes=np.bincount(ids.ravel());sizes[0]=0;index=int(np.argmax(sizes));assert index and sizes[index]>50,(rgb,roi)
    sy,sx=ndimage.find_objects(ids)[index-1];return [x0+sx.start,y0+sy.start,x0+sx.stop-1,y0+sy.stop-1]

for state in ('dialogue','result'):
    control=record['states'][state];kind='Next' if state=='dialogue' else 'Continue'
    overall=(int(width*(.153 if state=='dialogue' else .031)),int(height*.34),int(width*(.847 if state=='dialogue' else .427)),int(height*.957))
    buttons={};panels={};clips={};images={}
    for sample in ('short','longest-authored','long-start','long-end'):
        pic=source(folder/f'{state}-{sample}.png');images[sample]=pic
        paper=largest_component(pic,(229,216,193),6,overall)
        text_x=paper[0]+int((paper[2]-paper[0])*(.60 if state=='dialogue' else .0))
        end_x=paper[0]+int((paper[2]-paper[0])*(1. if state=='dialogue' else .69))
        cta=largest_component(pic,(49,78,73),2,(text_x,int(paper[1]+(paper[3]-paper[1])*.55),end_x,paper[3]))
        assert cta[2]-cta[0]>width*.035 and cta[3]-cta[1]>height*.024,(state,paper,cta)
        assert 0<=paper[0]<cta[0]<cta[2]<paper[2]<width and 0<=paper[1]<cta[1]<cta[3]<paper[3]<height,(state,paper,cta)
        buttons[sample]=cta;panels[sample]=paper
    button=buttons['short'];assert all(b==button for b in buttons.values()),buttons
    outer=panels['long-start'];assert outer==panels['long-end'],panels
    x0,y0,x1,y1=outer; a=images['long-start'][y0:y1+1,x0:x1+1].astype(np.int16);b=images['long-end'][y0:y1+1,x0:x1+1].astype(np.int16)
    substantial=np.max(abs(a-b),axis=2)>48
    ys,xs=np.where(substantial);assert len(xs)>100,(state,len(xs));movement=[int(xs.min()+x0),int(ys.min()+y0),int(xs.max()+x0),int(ys.max()+y0)]
    assert movement[1]>outer[1] and movement[3]<button[1],(state,outer,button,movement)
    assert control['text_preserved'] and control['scroll_start']==0 and 0<control['scroll_limit'] and abs(control['scroll_at_end']-control['scroll_limit'])<1
    data['controls'][state]={'widget':kind,'button_bounds_by_state':buttons,'panel_bounds_by_state':panels,
                             'changed_pixels_between_scroll_extremes':len(xs),'visibly_changed_region':movement,
                             'scroll_range_slate_units':control['scroll_limit'],'scroll_end_slate_units':control['scroll_at_end'],
                             'clearance_from_changing_text_to_button_px':button[1]-movement[3]-1,
                             'longest_authored':record['longest_authored'][state]}
data.update(complete=True,**{'pass':True});(folder/'painted-geometry.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
print('PASS',width,height,[(s,c['button_bounds_by_state']['short'],c['clearance_from_changing_text_to_button_px']) for s,c in data['controls'].items()])
