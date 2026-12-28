import pathlib,json,re,subprocess,datetime,html
from lxml import html as lh
from PIL import Image
D=pathlib.Path('dist')
posts=[json.loads(line) for line in open('posts.jsonl')]
byid={x['id']:x for x in posts}
h=lambda s:html.escape(str(s),quote=True)
published=[x for x in posts if x['status']=='publish']
assert len(posts)==len(published)==35
def path(p):
 return '/journal/'+(p['slug'] or re.sub('[^a-z0-9]+','-',p['title'].lower()).strip('-'))+'/'
def fmt(p):
 return datetime.datetime.fromisoformat(p["date"]).strftime('%B %-d, %Y')
icons={'search':'<circle cx="10.5" cy="10.5" r="7.4"/><path d="m16 16 5.2 5.2"/>','save':'<path d="M6 3h12a1 1 0 0 1 1 1v17l-7-4.5L5 21V4a1 1 0 0 1 1-1Z"/>','book':'<path d="M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5Q17 3 12 6v14"/>','close':'<path d="M5 5l14 14M19 5 5 19"/>','menu':'<path d="M3 6h18M3 12h18M3 18h18"/>','clock':'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>','lock':'<rect x="5" y="10" width="14" height="11" rx="2"/><path d="M8 10V7a4 4 0 1 1 8 0v3"/>'}
def icon(n):
 return '<svg viewBox="0 0 24 24" class="icon" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'+icons[n]+'</svg>'
def shell(title,content,active='Journal',body=''):
 nav=''.join(f'<a href="{url}" '+('aria-current="page"' if label==active else '')+'>'+label+'</a>' for label,url in [('Journal','/'),('Archive','/archive/')])
 return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
 <meta name="robots" content="noindex,nofollow"><meta name="referrer" content="no-referrer"><title>{h(title)} | Jeff Borghoff</title><link rel="icon" href="/ribbon.svg"><link rel="stylesheet" href="/style.css"><script defer src="/app.js"></script></head>
 <body class="{body}"><a href="#main" class="skip">Skip to content</a>
 <header><div class="wrap bar"><a class="brand" href="/"><img src="/ribbon.svg" alt="">Jeff Borghoff</a>
 <nav id="nav">{nav}</nav><div class="actions">
 <a class="savedLink" href="/saved/" aria-label="Saved stories">{icon('save')}<span>Saved</span></a>
 <button class="searchBtn" aria-label="Search journal">{icon('search')}</button>
 <button class="menu" aria-controls="nav" aria-expanded="false" aria-label="Menu">{icon('menu')}</button></div></div></header>
 <main id="main">{content}</main>
 <footer><div class="wrap"><a class="brand" href="/"><img src="/ribbon.svg" alt="">Jeff Borghoff</a><a href="/archive/">All posts</a><a href="https://borghoff.com/">Borghoff.com</a></div></footer>
 <dialog id="searchDialog"><form method="dialog" class="line"><h2>Search the journal</h2><button aria-label="Close search">{icon("close")}</button></form>
 <label class="input">{icon("search")}<input type="search" autofocus placeholder="Search titles and stories" aria-label="Search titles and stories" id="query"></label><div class="results" aria-live="polite"></div></dialog>
 <dialog id="light"><form method="dialog"><button aria-label="Close image">{icon("close")}</button></form><img alt=""><a class="full" target="_blank" rel="noopener">Open full image</a></dialog><div class="notice" role="status"></div></body></html>'''
def save(p,word=False):
 return f'<button class="save" aria-label="Save story" data-id="{p["id"]}" aria-pressed="false">{icon("save")}'+('<span>Save</span>' if word else '')+'</button>'
def out(url,s):
 p=D/url.strip('/')/'index.html';p.parent.mkdir(exist_ok=True,parents=True);p.write_text(s)
def media(m):
 with Image.open(D/'media'/(m['mid']+'.webp')) as im:w,ht=im.size
 return f'''<figure><button class="zoom" aria-label="Enlarge image, {h(m['alt'])}"><img loading="lazy" src="/media/{m['mid']}.webp" width="{w}" height="{ht}" alt="{h(m['alt'])}"></button></figure>'''
def render(p):
 parts=[];text=[]
 def flush():
  if not text:return
  buf=subprocess.run(['pandoc','-f','gfm-raw_html','-t','html5','--wrap=none','--no-highlight'],input='\n\n'.join(text),text=True,capture_output=True,check=True).stdout
  parts.append(buf.replace('<h1','<h2').replace('</h1>','</h2>'));text.clear()
 for b in p['blocks'][1:]:
  if isinstance(b,dict):flush();parts.append(media(b))
  elif b.startswith('**Image') or b.startswith('[Resolution](https://borghoff.com/wp-content/'):flush();parts.append('<aside class="sources">'+subprocess.check_output(['pandoc','-f','gfm-raw_html','-t','html5','--wrap=none'],input=b,text=True)+'</aside>')
  else:text.append(b)
 flush();return '\n'.join(parts)
catalog=[]
group=published
for ix,p in enumerate(group):
 body=render(p);doc=lh.fragment_fromstring(body,create_parent='div')
 text=' '.join(doc.text_content().split());minutes=max(1,round(len(text.split())/205))
 p['time']=f'{minutes} min read' if len(text.split())>=35 else 'Media'
 catalog.append(dict(id=p['id'],title=p['title'],date=fmt(p),year=p['date'][:4],path=path(p),words=text,time=p['time']))
 related=''
 for k,label in [(ix+1,'Older'),(ix-1,'Newer')]:
  if 0<=k<len(group):related+=f'<a href="{path(group[k])}"><small>{label} post</small>{h(group[k]["title"])}</a>'
 crumb='<a href="/archive/">Journal archive</a>'
 article=f'''<article class="reading"><div class="crumb">{crumb} <span>/</span> {fmt(p)}</div>
 <h1>{h(p['title'])}</h1><div class="tools"><span>Jeff Borghoff</span><span class="length">{p['time']}</span>
 <button id="size" aria-pressed="false" aria-label="Toggle large text">Aa</button>{save(p,True)}</div>
 <div class="copy">{body}</div><div class="related">{related}</div></article>'''
 out(path(p),shell(p['title'],article,'Journal','post'))
(D/'catalog.json').write_text(json.dumps(catalog,ensure_ascii=False))
def card(id,photo,topic):
 p=byid[id]
 m=next(x for x in p['blocks'] if type(x)==dict and x['mid']==str(photo))
 return f'''<article class="card"><a href="{path(p)}"><div class="pic"><img src="/media/{photo}.webp" alt="{h(m['alt'])}"></div><div class="kicker">{topic}</div><h3>{h(p['title'])}</h3><div class="meta">{fmt(p)} <span>·</span> {p['time']}</div></a>{save(p)}</article>'''
def rows(group):
 return ''.join(f'''<article data-row="{p['id']}" data-year="{p['date'][:4]}"><a href="{path(p)}"><time>{fmt(p)}</time><h3>{h(p['title'])}</h3><small>{p['time']}</small></a>{save(p)}</article>''' for p in group)
hero=f'''<section class="hero"><img src="/media/1617.webp" class="portrait" fetchpriority="high" alt="Jeff Borghoff speaking at the Alzheimer’s Association Leadership Summit">
<div class="wrap"><div class="intro"><div class="eyebrow">A personal journal</div>
<h1>My life with<br><em>Alzheimer’s</em></h1>
<p>Reflections on family, advocacy, and finding purpose after my diagnosis at age 51.</p>
<a class="cta" href="{path(byid[1198])}">{icon('book')} Read my story</a></div></div></section>'''
featured=f'''<section class="wrap picks"><div class="line"><h2>Featured stories</h2><a href="/archive/">View all posts</a></div><div class="grid">{card(1288,1291,'Advocacy')}{card(1400,1402,'Family')}{card(1893,1904,'Research')}</div></section>'''
latest=f'''<section class="latest"><div class="wrap"><h2>Latest entries</h2><div class="rows">{rows(published[:5])}</div><a class="cta" href="/archive/">Browse all 35 posts</a></div></section>'''
out('/',shell('My life with Alzheimer’s',hero+featured+latest,body='home'))
for key,label,group,desc in [('archive','Journal archive',published,'35 published posts from 2016 to 2023'),('saved','Saved stories',posts,'Your reading list is saved in this browser.')]:
 filters='';empty=''
 if key=='archive':
  filters=f'''<div class="filters"><label class="input">{icon("search")}<input type="search" id="filter" aria-label="Filter posts" placeholder="Search posts"></label><label class="years"><select aria-label="Filter by year" id="year"><option value="">All years</option>'''+''.join('<option>'+y+'</option>' for y in sorted(set(p['date'][:4] for p in group),reverse=True))+'''</select><svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M3 6l5 5 5-5"/></svg></label></div>'''
 if key=='saved':empty='<p id="empty" hidden>Use the bookmark on any story to save it here. <a href="/archive/">Browse the archive</a></p>'
 if key=='archive':empty='<p id="empty" hidden>No matching posts. <button id="reset">Clear filters</button></p>'
 out('/'+key+'/',shell(label,f'<section class="wrap collection"><h1>{label}</h1><p>{desc}</p>{filters}<div class="rows">{rows(group)}</div>{empty}</section>',key.title(),key))
