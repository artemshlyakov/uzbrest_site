#!/usr/bin/env python3
"""Build responsive copies without changing the approved source artwork.
Requires Pillow and fonttools[woff]. Run before build-seo.py after menu imports.
"""
import json,sys
from pathlib import Path
from PIL import Image
from fontTools import subset
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets/optimized';OUT.mkdir(exist_ok=True)
FORCE='--force' in sys.argv
def webp(im,path,width,quality=86):
 if not FORCE and path.exists():return Image.open(path).size
 im=im.copy();im.thumbnail((width,10000),Image.Resampling.LANCZOS);im.save(path,'WEBP',quality=quality,method=6)
 return im.size
# Main scenes: browser chooses a suitable width; originals remain for the gallery.
scenes={'host':'assets/basilik/host.webp','restaurant-photo':'assets/basilik/interior/restaurant-photo.jpg','bukhara':'assets/basilik/bukhara-illustration.webp','registan':'assets/basilik/registan-illustration.webp','dastarkhan':'assets/basilik/dastarkhan.webp'}
manifest={}
for name,src in scenes.items():
 im=Image.open(ROOT/src).convert('RGBA' if name=='host' else 'RGB');variants=[]
 for w in [768,1152,1536]:
  path=OUT/f'{name}-{w}.webp';webp(im,path,w,88 if name=='host' else 85);variants.append(f'assets/optimized/{path.name} {w}w')
 manifest[src]={'src':f'assets/optimized/{name}-1152.webp','srcset':', '.join(variants)}
for src,width in [('assets/basilik/basil-leaf-texture.webp',768),('assets/basilik/interior/climbing-vine.webp',512),('assets/basilik/interior/vine-companion.webp',512),('assets/basilik/interior/grapevine.webp',1000),('assets/basilik/interior/orange-pendant.webp',256)]:
 im=Image.open(ROOT/src);webp(im,OUT/Path(src).name,width)
# Lossless responsive copies of the approved customer wordmark.
for width in [320,560,840,1400]:
 im=Image.open(ROOT/'assets/basilik/brand/basilik-wordmark.png')
 im.thumbnail((width,10000),Image.Resampling.LANCZOS)
 im.save(OUT/f'wordmark-{width}.webp',lossless=True,method=6)
# Crop once at build time instead of loading every source inside eager SVG images.
raw=(ROOT/'menu-data.js').read_text();data=json.loads(raw[raw.index('{'):raw.rindex('}')+1])
source=ROOT/'scripts/data/menu-source.json'
if any('source' in i for i in data['items']):source.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
for item in data['items']:
 photo=item.get('photo')
 if photo and photo.get('crop'):
  im=Image.open(ROOT/photo['src']).convert('RGBA');x,y,w,h=photo['crop']
  for size in [320,640]:
   if not FORCE and (OUT/f"{item['id']}-{size}.webp").exists():continue
   cropped=im.transform((size,size),Image.Transform.EXTENT,(x,y,x+w,y+h),Image.Resampling.BICUBIC)
   cropped.save(OUT/f"{item['id']}-{size}.webp",'WEBP',quality=90,method=6)
  photo['thumbnail']=f"assets/optimized/{item['id']}-320.webp"
  photo['srcset']=f"assets/optimized/{item['id']}-320.webp 320w, assets/optimized/{item['id']}-640.webp 640w"
 if 'source' in item:
  item['aliases']=item['source'].get('aliases',[]);del item['source']
(ROOT/'menu-data.js').write_text('// Runtime menu; source provenance: scripts/data/menu-source.json\nwindow.TEBURASI_MENU = '+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n')
# Keep Cyrillic, Latin/Uzbek punctuation and currency; retain OpenType shaping.
for name in ['amatic-bold','caveat','manrope-regular','manrope-bold']:
 options=subset.Options();options.flavor='woff2';options.layout_features=['*']
 font=subset.load_font(str(ROOT/f'assets/{name}.ttf'),options)
 worker=subset.Subsetter(options);worker.populate(unicodes=list(range(0x370))+list(range(0x400,0x530))+list(range(0x2000,0x2070))+list(range(0x20a0,0x20d0))+[0x2116]+list(range(0x2190,0x2200)))
 worker.subset(font);subset.save_font(font,str(OUT/f'{name}.woff2'),options)
(OUT/'responsive.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Built responsive scenes, 74 cropped dish photos and WOFF2 fonts')
