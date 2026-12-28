from pathlib import Path
from PIL import Image
import json,re
from lxml import html
root=Path('dist')
pages=list(root.rglob("index.html"))
assert len(pages)==38
seen=[];files=[]
for path in pages:
 doc=html.parse(str(path))
 assert len(doc.xpath('//h1'))==1,path
 assert 'library-file:' not in path.read_text() and 'wp-admin' not in path.read_text()
 for url in doc.xpath('//@href|//@src'):
  if url.startswith('/'):
   dest=root/url.lstrip('/')
   if url.endswith('/'):dest=dest/'index.html'
   assert dest.is_file(),(path,url)
  else:assert url.startswith(('https://','http://','#')),url
 if doc.xpath('//article[@class="reading"]'):
  seen.append(doc.xpath('//h1')[0].text_content())
  files+=doc.xpath('//figure//img/@src')
for f in set(files):
 with Image.open(root/f.lstrip('/')) as im:
  im.load()
assert len(files)==45 and len(set(files))==44
catalog=json.load(open(root/'catalog.json'))
assert sorted(i['title'] for i in catalog)==sorted(seen)
assert {p['id'] for p in catalog}==set([2919,2895,2888,2886,2883,2661,2135,1893,1730,1716,1656,1641,1565,1545,1523,1450,1431,1416,1400,1369,1330,1288,1278,1276,1268,1241,1213,1198,1188,1177,1150,1127,1104,1080,85])
assert not (root/'drafts').exists()
assert all(p['path'].startswith('/journal/') for p in catalog)
assert {str(p.relative_to(root)) for p in (root/'media').iterdir()}=={src.lstrip('/') for src in files}
for file in pages+[root/'catalog.json',root/'app.js']:
 assert '/drafts/' not in file.read_text() and 'Unpublished drafts' not in file.read_text()
assert len(set(x['path'] for x in catalog))==35
for record in catalog:
 target=root/record['path'][1:]/'index.html'
 assert record['title']==html.parse(str(target)).xpath('//h1')[0].text_content()
print('35 published posts, 45 image placements, 44 image files, no missing local links.')
