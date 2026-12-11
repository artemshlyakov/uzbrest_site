#!/usr/bin/env python3
"""Generate crawlable menu, metadata and sitemap from the current menu data.
SITE_URL may override the production root when moving to the restaurant domain.
"""
from pathlib import Path
from html import escape as e
import json,os,re,hashlib
ROOT=Path(__file__).resolve().parents[1]
URL=os.environ.get('SITE_URL','https://artemshlyakov.github.io/uzbrest_site/').rstrip('/')+'/'
raw=(ROOT/'menu-data.js').read_text();data=json.loads(raw[raw.index('{'):raw.rindex('}')+1])
TITLE='Чайхана Базилик — ресторан узбекской кухни во Владимире'
DESC='Чайхана «Базилик» во Владимире: узбекская кухня, плов, манты, самса, шашлык и шаурма. Меню с фотографиями, описаниями блюд и ценами.'
MENU_TITLE='Меню и цены — Чайхана Базилик во Владимире'
MENU_DESC='Меню чайханы «Базилик» во Владимире: плов, манты, лагман, шашлык, шаурма, самса, салаты и напитки. Фотографии, состав, порции и цены блюд.'
restaurant={'@type':'Restaurant','@id':URL+'#restaurant','name':'Чайхана Базилик','alternateName':'Базилик','url':URL,'image':URL+'assets/optimized/dastarkhan-1152.webp','logo':URL+'assets/basilik/brand/basilik-round.png','description':DESC,'servesCuisine':['Узбекская','Восточная'],'address':{'@type':'PostalAddress','addressLocality':'Владимир','addressRegion':'Владимирская область','addressCountry':'RU'},'areaServed':{'@type':'City','name':'Владимир'},'hasMenu':{'@id':URL+'menu/#menu'}}
def menu_schema():
 sections=[]
 for category in dict.fromkeys(i['category'] for i in data['items']):
  items=[]
  for i in data['items']:
   if i['category']!=category:continue
   item={'@type':'MenuItem','name':i['name'],'description':i['description'],'offers':{'@type':'Offer','price':str(i['price']),'priceCurrency':'RUB'}}
   if i.get('photo'):item['image']=URL+i['photo'].get('thumbnail',i['photo']['src'])
   items.append(item)
  sections.append({'@type':'MenuSection','name':category,'hasMenuItem':items})
 return {'@type':'Menu','@id':URL+'menu/#menu','name':'Меню Чайханы Базилик','url':URL+'menu/','inLanguage':'ru','hasMenuSection':sections}
def metadata(menu=False):
 url=URL+('menu/' if menu else '');title=MENU_TITLE if menu else TITLE;desc=MENU_DESC if menu else DESC
 graph=[restaurant,{'@type':'WebSite','@id':URL+'#website','url':URL,'name':'Чайхана Базилик','inLanguage':'ru'}, {'@type':'WebPage','@id':url+'#webpage','url':url,'name':title,'description':desc,'inLanguage':'ru','isPartOf':{'@id':URL+'#website'},'about':{'@id':URL+'#restaurant'}}]
 if menu:graph.extend([menu_schema(),{'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Чайхана Базилик','item':URL},{'@type':'ListItem','position':2,'name':'Меню','item':URL+'menu/'}]}])
 tags=[f'<link rel="canonical" href="{url}"/>',f'<meta property="og:type" content="website"/>',f'<meta property="og:locale" content="ru_RU"/>',f'<meta property="og:site_name" content="Чайхана Базилик"/>',f'<meta property="og:title" content="{e(title)}"/>',f'<meta property="og:description" content="{e(desc)}"/>',f'<meta property="og:url" content="{url}"/>',f'<meta property="og:image" content="{URL}assets/optimized/dastarkhan-1152.webp"/>','<meta property="og:image:alt" content="Узбекский дастархан: плов, манты, лепёшка и чай"/>','<meta name="twitter:card" content="summary_large_image"/>',f'<meta name="twitter:title" content="{e(title)}"/>',f'<meta name="twitter:description" content="{e(desc)}"/>',f'<meta name="twitter:image" content="{URL}assets/optimized/dastarkhan-1152.webp"/>','<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+'</script>']
 return '<!-- SEO:begin -->\n'+'\n'.join(tags)+'\n<!-- SEO:end -->'
styles=['styles.css','redesign.css','polish.css','basilik.css','interior.css','interior-chandelier.css','brand.css']
bundle='\n'.join('/* '+name+' */\n'+(ROOT/name).read_text() for name in styles)
(ROOT/'site.css').write_text(bundle)
version=hashlib.sha256(bundle.encode()).hexdigest()[:10]
source=(ROOT/'index.html').read_text();
for name in styles+['site.css']:
 source=re.sub(r'<link href="'+re.escape(name)+r'(?:\?[^"]*)?" rel="stylesheet"/>','',source)
source=source.replace('</head>',f'<link href="site.css?v={version}" rel="stylesheet"/>\n</head>');source=re.sub(r'<!-- SEO:begin -->.*?<!-- SEO:end -->\n?','',source,flags=re.S)
source=re.sub(r'<title>.*?</title>',f'<title>{TITLE}</title>',source)
source=re.sub(r'<meta content="[^"]*" name="description"/>',f'<meta content="{DESC}" name="description"/>',source)
source=source.replace('href="#menu/all"','href="menu/"')
source=source.replace('Добро пожаловать в «Базилик».<br/>Владимир с восточным акцентом.','Добро пожаловать в «Базилик».<br/>Узбекская кухня во Владимире.')
source=re.sub(r'\n{2,}', '\n', source)
(ROOT/'index.html').write_text(source.replace('</head>',metadata()+'\n</head>'))
# Server-render the same cards used by menu.js. Search and dialogs hydrate on load.
def card(i):
 photo=i.get('photo');image=''
 if photo:image=f'<img src="{photo.get("thumbnail",photo["src"])}" srcset="{photo.get("srcset","")}" sizes="(max-width:620px) 44vw, (max-width:820px) 30vw, 270px" width="640" height="640" alt="{e(i["name"])}" loading="lazy" decoding="async"/>'
 price=f'{i["price"]:,}'.replace(',',' ')+' ₽'
 return f'<article class="catalog-dish"><button type="button" class="catalog-dish-photo" aria-label="Подробнее: {e(i["name"])}"><div class="catalog-photo">{image}</div></button><h3><button type="button">{e(i["name"])}</button></h3><p class="catalog-description">{e(i["description"])}</p><div class="catalog-price"><strong>{price}</strong><span>{e(i["portion"])}</span></div><div class="catalog-offers" aria-hidden="true"></div></article>'
groups=[]
for category in data['foodCategories']:
 groups.append('<section class="food-menu-group"><h2 class="catalog-group-title">'+e(category)+'</h2><div class="catalog-food-grid">'+''.join(card(i) for i in data['items'] if i['food'] and i['category']==category)+'</div></section>')
menu=source.replace('<base href="./"/>','<base href="../"/>').replace('<div id="landing-site">','<div id="landing-site" hidden="">').replace('class="full-menu-page paper-section" hidden=""','class="full-menu-page paper-section"')
# Hidden landing artwork must not compete with visible menu thumbnails.
cut=menu.index('<main class="full-menu-page')
hidden=menu[:cut]
hidden=re.sub(r'fetchpriority="(?:high|low)"','',hidden)
hidden=re.sub(r'<img(?![^>]*loading=)', '<img loading="lazy"', hidden)
menu=hidden+menu[cut:]
menu=menu.replace('<div id="catalog-results"></div>','<div id="catalog-results">'+''.join(groups)+'</div>')
# A no-script visitor can also read drinks without interacting with the tabs.
drinks='<section class="bar-menu-group"><h2>Напитки</h2>'+''.join('<article class="bar-menu-row"><h3>'+e(i['name'])+'</h3><span>'+e(i['portion'])+' · '+str(i['price'])+' ₽</span></article>' for i in data['items'] if not i['food'])+'</section>'
menu=menu.replace('<div id="catalog-results">','<noscript>'+drinks+'</noscript><div id="catalog-results">',1)
menu=menu.replace(f'<title>{TITLE}</title>',f'<title>{MENU_TITLE}</title>').replace(f'content="{DESC}" name="description"',f'content="{MENU_DESC}" name="description"')
menu=menu.replace('data-menu-back="" href="#top"','data-menu-back="" href="./#top"')
menu=menu.replace('</head>',metadata(True)+'\n</head>')
(ROOT/'menu').mkdir(exist_ok=True);(ROOT/'menu/index.html').write_text(menu)
(ROOT/'robots.txt').write_text('User-agent: *\nAllow: /\n\nSitemap: '+URL+'sitemap.xml\n')
(ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n<url><loc>'+URL+'</loc></url>\n<url><loc>'+URL+'menu/</loc></url>\n</urlset>\n')
print('Built homepage SEO, crawlable /menu/, sitemap and robots.txt')
