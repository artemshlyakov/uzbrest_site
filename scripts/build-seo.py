#!/usr/bin/env python3
"""Generate crawlable menu, metadata and sitemap from the current menu data.
SITE_URL may override the production root when moving to the restaurant domain.
"""
from pathlib import Path
from urllib.parse import urlencode
from html import escape as e
import json,os,re,hashlib
ROOT=Path(__file__).resolve().parents[1]
URL=os.environ.get('SITE_URL','https://bazilik33.ru/').rstrip('/')+'/'
venue=json.loads((ROOT/'venue.json').read_text())
photos=venue['photos']
videos=venue.get('videos',[])
pages=venue['pages']
TITLE='Ресторан узбекской кухни во Владимире — чайхана Базилик'
DESC=f"Чайхана Базилик у железнодорожного вокзала Владимира. Плов в казане, шашлык на углях, манты и самса. {venue['street']}, ежедневно {venue['hours']}."
MENU_TITLE='Плов и шашлык во Владимире — меню чайханы Базилик'
MENU_DESC=f"Меню чайханы Базилик во Владимире. Узбекский плов, лагман, манты, шашлык из баранины, рыба на углях и ташкентский чай. Заказы по телефону {venue['phone']}."
restaurant={'@type':'Restaurant','@id':URL+'#restaurant','name':'Чайхана Базилик','alternateName':'Базилик','url':URL,'logo':URL+'assets/basilik/brand/basilik-round.png','description':DESC,'servesCuisine':['Узбекская','Восточная'],'address':{'@type':'PostalAddress','addressLocality':'Владимир','addressRegion':'Владимирская область','addressCountry':'RU'},'areaServed':{'@type':'City','name':'Владимир'},'hasMenu':{'@id':URL+'menu/#menu'}}
restaurant['address']['streetAddress']=venue['street']
address='г. Владимир, '+venue['street']
hours=e(venue['hours'])
place=venue['yandex']
maps=place['card']
org=f"https://yandex.ru/maps/org/bazilik/{place['oid']}/"
widget='https://yandex.ru/map-widget/v1/?'+urlencode({
 'mode':'search','oid':place['oid'],'ol':'biz','z':17,'lang':'ru_RU'})
route=org+'?'+urlencode({
 'mode':'routes','rtext':f"~{place['latitude']:.6f},{place['longitude']:.6f}",
 'rtt':'pd','ruri':f"~ymapsbm1://org?oid={place['oid']}"},safe=',')
opens,closes=venue['hours'].split('–')
restaurant.update({
 'image':[URL+photo['src'] for photo in photos],
 'hasMap':maps, 'sameAs':[org], 'menu':URL+'menu/',
 'geo':{'@type':'GeoCoordinates','latitude':place['latitude'],'longitude':place['longitude']},
 'openingHoursSpecification':[{'@type':'OpeningHoursSpecification',
  'dayOfWeek':['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'],
  'opens':opens,'closes':closes}],
})
if venue['phone']:
 restaurant['telephone']=re.sub(r'[^+0-9]','',venue['phone'])

def dish_info(name):
 item={'@type':'MenuItem','name':name}
 description=venue.get('dishDescriptions',{}).get(name)
 if description:item['description']=description
 return item

def menu_schema():
 result={'@type':'Menu','@id':URL+'menu/#menu','name':'Меню Чайханы Базилик','url':URL+'menu/','inLanguage':'ru'}
 if pages:
  result['image']=[URL+page['src'] for page in pages]
  result['hasMenuSection']=[{'@type':'MenuSection','name':page['title'],'image':URL+page['src'],
    'hasMenuItem':[dish_info(dish) for dish in page.get('dishes',[])]} for page in pages]
 return result
def metadata(menu=False):
 cover=pages[0]['src'] if menu and pages else photos[0]['src']
 alt='Меню чайханы Базилик во Владимире' if menu else 'Интерьер чайханы Базилик во Владимире'
 url=URL+('menu/' if menu else '');title=MENU_TITLE if menu else TITLE;desc=MENU_DESC if menu else DESC
 graph=[restaurant,{'@type':'WebSite','@id':URL+'#website','url':URL,'name':'Чайхана Базилик','inLanguage':'ru'}, {'@type':'WebPage','@id':url+'#webpage','url':url,'name':title,'description':desc,'inLanguage':'ru','isPartOf':{'@id':URL+'#website'},'about':{'@id':URL+'#restaurant'}}]
 graph[1]['publisher']={'@id':restaurant['@id']}
 graph[2]['mainEntity']={'@id':URL+'menu/#menu' if menu else restaurant['@id']}
 graph[2]['primaryImageOfPage']={'@type':'ImageObject','contentUrl':URL+cover,'caption':alt}
 if not menu:
  graph.append({'@type':'ImageGallery','@id':URL+'#gallery','url':URL+'#gallery','name':'Интерьер чайханы Базилик','about':{'@id':URL+'#restaurant'},'isPartOf':{'@id':URL+'#webpage'},'image':[
   {'@type':'ImageObject','contentUrl':URL+p['src'],'thumbnailUrl':URL+p['preview'],'caption':p['title']} for p in photos]})
  graph[2]['video']=[{'@type':'VideoObject','name':v['title'],'description':v['description'],
   'thumbnailUrl':URL+v['poster'],'contentUrl':URL+v['src'],'uploadDate':v['uploadDate'],
   'duration':f"PT{v['duration']}S",'inLanguage':'ru','about':{'@id':URL+'#restaurant'}} for v in videos]
 if menu:graph.extend([menu_schema(),{'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Чайхана Базилик','item':URL},{'@type':'ListItem','position':2,'name':'Меню','item':URL+'menu/'}]}])
 tags=[f'<link rel="canonical" href="{url}"/>',f'<meta property="og:type" content="website"/>',f'<meta property="og:locale" content="ru_RU"/>',f'<meta property="og:site_name" content="Чайхана Базилик"/>',f'<meta property="og:title" content="{e(title)}"/>',f'<meta property="og:description" content="{e(desc)}"/>',f'<meta property="og:url" content="{url}"/>',f'<meta property="og:image" content="{URL}{cover}"/>',f'<meta property="og:image:alt" content="{alt}"/>',f'<meta name="twitter:image:alt" content="{alt}"/>','<meta name="twitter:card" content="summary_large_image"/>',f'<meta name="twitter:title" content="{e(title)}"/>',f'<meta name="twitter:description" content="{e(desc)}"/>',f'<meta name="twitter:image" content="{URL}{cover}"/>','<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+'</script>']
 return '<!-- SEO:begin -->\n'+'\n'.join(tags)+'\n<!-- SEO:end -->'
styles=['styles.css','redesign.css','polish.css','basilik.css','interior.css','interior-chandelier.css','brand.css','venue.css','reader.css']
bundle='\n'.join('/* '+name+' */\n'+(ROOT/name).read_text() for name in styles)
(ROOT/'site.css').write_text(bundle)
version=hashlib.sha256(bundle.encode()).hexdigest()[:10]
source=(ROOT/'index.html').read_text()
source=re.sub(r'<div id="live-map"[^>]*>',f'<div id="live-map" data-widget="{e(widget)}" hidden>',source)
source=re.sub(r'(class="ink-button red-button map-route" href=")[^"]+',lambda m:m[1]+e(route),source)
source=re.sub(r'<script type="application/json" id="menu-pages">.*?</script>\n?', '', source, flags=re.S)
for name in styles+['site.css']:
 source=re.sub(r'<link href="'+re.escape(name)+r'(?:\?[^"]*)?" rel="stylesheet"/>','',source)
source=source.replace('</head>',f'<link href="site.css?v={version}" rel="stylesheet"/>\n</head>');source=re.sub(r'<!-- SEO:begin -->.*?<!-- SEO:end -->\n?','',source,flags=re.S)
source=re.sub(r'<title>.*?</title>',f'<title>{TITLE}</title>',source)
source=re.sub(r'<meta content="[^"]*" name="description"/>',f'<meta content="{DESC}" name="description"/>',source)
source=source.replace('href="#menu/all"','href="menu/"')
source=re.sub(r'\n{2,}', '\n', source)
def section(name, html):
 global source
 start,end=f'<!-- {name}:start -->',f'<!-- {name}:end -->'
 source=source[:source.index(start)]+start+'\n'+html+'\n'+source[source.index(end):]

def payload(name, values):
 return '<script type="application/json" id="'+name+'">'+json.dumps(values,ensure_ascii=False).replace('</','<\\/')+'</script>'

section('opening',f'''<p class="hero-description"><span><b class="opening-verb">Мы открылись</b> <time datetime="2026-12-22">22 декабря</time></span>
<span>Владимир, {e(venue['street'])} <i aria-hidden="true">·</i> {hours}</span></p>''')
section('city',f'''<p><a target="_blank" rel="noopener noreferrer" href="{maps}">{e(address)}</a></p><p>Часы работы · {hours}</p>''')
phone_icon='<svg aria-hidden="true" class="ui-icon" viewBox="0 0 24 24"><path d="M4 3l4-1 3 6-3 2c1 3 3 5 6 6l2-3 6 3-1 4c-2 5-11-1-14-4S-1 5 4 3Z"/></svg>'
pin_icon='<svg aria-hidden="true" class="ui-icon" viewBox="0 0 24 24"><path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="3"/></svg>'
visit_phone=''
contacts=[]
if venue['phone']:
 number=re.sub(r'[^+0-9]','',venue['phone'])
 contacts.append(f'<a class="ink-button red-button" href="tel:{number}" title="{e(venue["phone"])}">{phone_icon}Позвонить</a>')
 visit_phone=f'''<div class="visit-phone">
 <p>Телефон для заказов<a href="tel:{number}">{e(venue['phone'])}</a></p>
 <a class="ink-button red-button" href="tel:{number}">{phone_icon}Позвонить</a>
</div>'''
section('location',f'''<address>
 <p>Чайхана Базилик</p>
 <a class="visit-address" href="{maps}" target="_blank" rel="noopener noreferrer">{pin_icon}{e(address)}</a>
 <span>Часы работы · {hours}</span>
</address>
{visit_phone}''')
if venue['message']:
 assert venue['message'].startswith('https://')
 contacts.append(f'<a class="pill" href="{e(venue["message"])}" target="_blank" rel="noopener noreferrer">Написать</a>')
section('contacts',f'''<p class="booking-details">{e(address)}<br/>Часы работы · {hours}</p>
<div class="booking-actions">
 {''.join(contacts)}
 <a class="ink-button red-button" data-open-menu href="menu/"><svg aria-hidden="true" class="ui-icon" viewBox="0 0 24 24"><use href="#ui-notebook-text"/></svg>Посмотреть меню</a>
 <a class="ink-button red-button" href="{maps}" target="_blank" rel="noopener noreferrer">{pin_icon}Мы на карте</a>
</div>''')

# Keep the reader and the accessible list tied to the same printed pages.
order = ''
if venue.get('menuPhone') or venue['phone']:
 phone = venue.get('menuPhone') or venue['phone']
 dial = re.sub(r'[^+0-9]', '', phone)
 order = f'''<a href="tel:{dial}" title="{e(phone)}" class="ink-button red-button book-call">{phone_icon}Позвонить и заказать</a>'''
options = ''.join(f'<option value="{i}">{i}. {e(item["title"])}</option>' for i,item in enumerate(pages,1))
section('book',f'''<dialog id="reader" aria-label="Книга меню чайханы Базилик">
 <div class="book-tools">
  <button type="button" class="home-book ink-button">Обложка</button>
  <div class="book-index">
   <span aria-hidden="true" class="book-label">Оглавление</span>
   <select aria-label="Перейти к разделу меню"><option value="0">Оглавление</option>{options}</select>
  </div>
  <button type="button" class="ink-button book-close" data-close aria-label="Закрыть меню">×</button>
 </div>
 <div class="desk">
  <div class="binding"></div>
  <div class="magnified" hidden></div>
 </div>
 <div class="reader-controls">
  <button type="button" class="ink-button" data-turn="-1" aria-label="Предыдущая страница">‹</button>
  <output aria-live="polite">Обложка</output>
  <button type="button" class="ink-button" data-turn="1" aria-label="Следующая страница">›</button>
  <button type="button" class="ink-button enlarge" aria-label="Увеличить страницу">Увеличить</button>
 </div>
 <div class="book-actions">{order}<a class="list-link ink-button" href="menu/"><svg aria-hidden="true" class="ui-icon" viewBox="0 0 24 24"><use href="#ui-notebook-text"/></svg>Меню списком</a></div>
</dialog>''' if pages else '')

photo_links=''.join(
 f'<a class="album-cover" href="{e(item["src"])}"><img width="{item.get("width",900)}" height="{item.get("height",675)}" src="{e(item["preview"])}" alt="{e(item["title"])}" loading="lazy" decoding="async"/></a>'
 for item in photos)
clips=''.join(f'''<a href="{e(v['src'])}" class="clip" aria-label="Смотреть видео: {e(v['title'])}" aria-haspopup="dialog">
<img src="{e(v['poster'])}" loading="lazy" decoding="async" width="540" height="960" alt=""/>
<span>{v['duration']//60}:{v['duration']%60:02}</span><strong>{e(v['title'])}</strong></a>''' for v in videos)
filmstrip=f'''<section class="films" aria-labelledby="films-title">
<h3 id="films-title">На кухне чайханы Базилик</h3>
<div class="clips">{clips}</div>
<dialog id="film" aria-labelledby="film-title">
<header><h3 id="film-title"></h3><button data-close type="button" aria-label="Закрыть видео">×</button></header>
<video controls playsinline preload="none"></video>
</dialog></section>''' if clips else ''
section('photos',f'''<div class="album" id="gallery" role="region" aria-label="Галерея ресторана">
<div class="album-track snap-track">{photo_links}</div>
<div class="album-bar"><span>Галерея ресторана</span><button data-move="-1" aria-label="Предыдущий снимок">‹</button><output>1 / {len(photos)}</output><button data-move="1" aria-label="Следующий снимок">›</button></div>
</div>{filmstrip}'''+payload('photos',photos))

callouts=['Главный на нашем столе','Ещё один? Конечно!','С пылу, с жару','Хлебом встречаем']
specials=[('Плов','Пряный рис, мясо и аромат большого казана.'),('Манты','Нежное тесто, сочная начинка. Всё как любим.'),('Самса','Румяная корочка. Самое вкусное внутри.'),('Лепёшка','Горячая, душистая — разломите на всех.')]
def card(index):
 if pages:
  page=pages[index]
  alt=', '.join(page.get('dishes',[])[:3]) or page['title']
  responsive = (f' srcset="{e(page["thumb"])} 400w, {e(page["preview"])} 720w" '
                'sizes="(max-width:900px) 44vw, 265px"') if page.get('thumb') else ''
  return f'''<a href="{e(page['src'])}" data-sheet="{index}" class="sheet"><img loading="lazy" decoding="async" width="{page['width']}" height="{page['height']}" src="{e(page['preview'])}"{responsive} alt="Меню — {e(alt)}"/><span>{e(page['title'])} <svg aria-hidden="true" class="ui-icon" viewBox="0 0 24 24"><use href="#ui-zoom-in"/></svg></span></a>'''
 name,copy=specials[index]
 return f'<div class="special"><span aria-hidden="true">✻</span><h3>{name}</h3><p>{copy}</p></div>'
featured=[n for n,p in enumerate(pages) if p.get('featured')] or list(range(min(4,len(pages) or 4)))
section('cards','<div class="sheets highlights">'+''.join(f'<figure><span class="food-callout">{e(note)}</span>{card(index)}</figure>' for note,index in zip(callouts,featured))+'</div>')
shared=source[source.index('<!-- shared dialogs -->'):]
shared=shared.replace('<!-- shared dialogs -->','<!-- shared dialogs -->\n'+payload('menu-pages',[{k:v for k,v in page.items() if k != 'dishes'} for page in pages]))
home=source[:source.index('<!-- shared dialogs -->')]+shared
# The two routes have independent static markup and metadata.
home=re.sub(r'(<script defer[^>]*src="[^"]+?\.js)\?[^"]+',lambda m:m[1]+'?v='+hashlib.sha256((ROOT/m[1].split('"')[-1]).read_bytes()).hexdigest()[:10],home)
head=home[:home.index('<div id="landing-site">')]
(ROOT/'index.html').write_text(home.replace('</head>',metadata()+'\n</head>'))
menu=head.replace('<base href="./"/>','<base href="../"/>').replace(TITLE,MENU_TITLE).replace(DESC,MENU_DESC)
menu=menu.replace('</head>',metadata(True)+'\n</head>').replace('href="#main"','href="menu/#main"')
menu+='<main class="full-menu-page paper-section" id="full-menu-page"><div class="wrap catalog-heading" id="main"><div><a class="hand-note" href="./">‹ На главную</a><h1 aria-label="Меню чайханы Базилик во Владимире">Меню <em>чайханы</em></h1></div><p class="hand-note">Узбекская кухня во Владимире</p></div>'
if pages:
 menu+='''<div class="wrap catalog-book"><button type="button" hidden class="ink-button red-button" data-open-menu><svg aria-hidden="true" class="ui-icon" viewBox="0 0 24 24"><path d="M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14"/></svg>Открыть книгу меню</button>'''+order+'</div>'
if not pages:
 menu+='<p class="wrap early">Обновляем меню. А пока — четыре любимых блюда.</p>'
menu+='<div class="wrap sheets" id="menu">'+''.join(card(i).replace('<h3>', '<h2>').replace('</h3>', '</h2>') for i in range(len(pages) or 4))+'</div>'
if any(p.get('dishes') for p in pages):
 menu+='<details class="wrap transcript"><summary>Блюда в меню</summary>'
 menu+=f'<p>В чайхане Базилик можно поесть рядом с железнодорожным вокзалом Владимира. Ждём вас ежедневно с {opens} до {closes} по адресу <a href="{maps}" target="_blank" rel="noopener noreferrer">{e(venue["street"])}</a>.</p>'
 menu+='<p>Если любите супы погуще, попробуйте маставу с рисом. На компанию возьмите шашлык из баранины, люля-кебаб и овощи на мангале. Из рыбы на углях готовим форель, дорадо и сёмгу.'
 if venue['phone']:
  menu+=f' Цены и наличие блюд можно уточнить по телефону <a href="tel:{number}">{e(venue["phone"])}</a>.'
 menu+='</p>'
 for page in pages:
  if not page.get('dishes'):continue
  menu+=f'<h2>{e(page["title"])}</h2><ul>'
  for name in page['dishes']:
   detail=dish_info(name).get('description','')
   menu+=f'<li><strong>{e(name)}</strong> {e(detail)}</li>'
  menu+='</ul>'
 menu+='</details>'
menu+='''<div class="wrap catalog-bottom"><a class="hand-link bottom-back" href="./">‹ На главную</a><div class="legal-links"><button type="button" class="settings-link" data-settings>Настройки cookie</button><a class="settings-link" href="privacy/">Конфиденциальность</a></div><button class="ink-button red-button" data-booking>Оставить нам столик</button></div>
<nav aria-label="Действия в меню" class="catalog-mobile-bar floating-nav"><a href="./" data-menu-back>‹ На главную</a><button data-booking>Забронировать <svg aria-hidden="true" class="ui-icon nav-seat" viewBox="0 0 32 32"><use href="#ui-seat"/></svg></button></nav></main>'''+shared
menu=menu.replace('<use href="#','<use href="menu/#')
(ROOT/'menu').mkdir(exist_ok=True)
(ROOT/'menu/index.html').write_text(menu)
(ROOT/'robots.txt').write_text('User-agent: *\nAllow: /\nClean-param: utm_source&utm_medium&utm_campaign&utm_content&utm_term&yclid&gclid /\n\nSitemap: '+URL+'sitemap.xml\n')
def sitemap_entry(path,images,clips=()):
 links=''.join(f'<image:image><image:loc>{e(URL+i["src"])}</image:loc></image:image>' for i in images)
 for v in clips:
  links+=f"""<video:video><video:thumbnail_loc>{e(URL+v['poster'])}</video:thumbnail_loc>
<video:title>{e(v['title'])}</video:title><video:description>{e(v['description'])}</video:description>
<video:content_loc>{e(URL+v['src'])}</video:content_loc><video:duration>{v['duration']}</video:duration></video:video>"""
 return f'<url><loc>{e(URL+path)}</loc>{links}</url>'
(ROOT/'sitemap.xml').write_text("""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1" xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">
"""+sitemap_entry('',photos,videos)+'\n'+sitemap_entry('menu/',pages)+'\n</urlset>\n')
