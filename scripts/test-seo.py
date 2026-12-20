from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse
from xml.etree import ElementTree as ET
from decimal import Decimal
import csv,json,re,subprocess
from ledger import load_ledger
_,records=load_ledger()
D=Path(__file__).resolve().parents[1]/'dist'
BASE='https://izmirbutce.senihbayankulu.com'
class Page(HTMLParser):
 def __init__(self,html):
  super().__init__(); self.canonical=[]; self.icons=[]; self.hrefs=[]; self.descriptions=[]; self.h1=0;self.lang=None;self.title=0;self.schema=[];self.snippet=None;self.ids=set();self.feed(html)
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='html':self.lang=a.get('lang')
  if tag=='h1':self.h1+=1
  if tag=='title':self.title+=1
  if tag=='link' and a.get('rel')=='canonical':self.canonical.append(a['href'])
  if tag=='link' and a.get('rel')=='icon':self.icons.append(a.get('href'))
  if tag=='meta' and a.get('name')=='description':self.descriptions.append(a['content'])
  if tag=='a' and 'href' in a:self.hrefs.append(a['href'])
  if tag=='script' and a.get('type')=='application/ld+json':self.snippet=''
  if 'id' in a:self.ids.add(a['id'])
 def handle_data(self,data):
  if self.snippet is not None:self.snippet+=data
 def handle_endtag(self,tag):
  if tag=='script' and self.snippet is not None:self.schema.append(json.loads(self.snippet));self.snippet=None
def physical(path):
 name=path.lstrip('/') or 'index.html'
 return D/(name if '.' in name else name+'.html')
urls=[n.text for n in ET.parse(D/'sitemap.xml').getroot().iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
assert len(urls)==len(set(urls))==11+len(records)
for u in urls:
 path=urlparse(u).path
 p=physical(path); assert p.is_file(),p
 page=Page(p.read_text()); assert page.canonical==[u] and page.lang=='tr' and page.h1==1 and page.title==1 and len(page.descriptions)==1 and page.schema,p
 assert page.icons==['/favicon.svg'] and physical(page.icons[0]).is_file(),p
 for h in page.hrefs:
  if h.startswith('/'):
   file=physical(urlparse(h).path);assert file.is_file(),(p,h)
 assert 'İzmir' in p.read_text()
 if path.startswith('/butce-'):assert any(node.get('@type')=='Dataset' for s in page.schema for node in s['@graph'])
for y,record in records.items():
 expected=Decimal(record['expected_totals']['actual'])/100
 with (D/f'izmir-butce-{y}.csv').open(encoding='utf-8-sig') as f:
  rows=list(csv.DictReader(f));assert len(rows)==9 and len(set(r['ekonomik_kod'] for r in rows))==9
  assert sum(Decimal(r['gerceklesen_try']) for r in rows)==expected
  assert all(Decimal(r['net_try'])-Decimal(r['gerceklesen_try'])==Decimal(r['iptal_try']) for r in rows)
icon=ET.parse(D/'favicon.svg').getroot(); assert icon.tag=='{http://www.w3.org/2000/svg}svg' and icon.get('viewBox')=='0 0 48 48'
html=(D/'index.html').read_text(); assert len(re.findall(r'<tr>',re.search('<tbody id="rows">(.*?)</tbody>',html,re.S)[1]))==9
home_title=re.search(r'<title>(.*?)</title>',html,re.S)[1]
assert len(home_title)<=60 and str(min(records)) in home_title and str(max(records)) in home_title
js=re.search(r'<script>\s*(.*?)</script>',html,re.S)[1]
subprocess.run(['node','--check','-'],input=js,text=True,check=True)
assert BASE+'/sitemap.xml' in (D/'robots.txt').read_text()
assert {int(y) for y in json.loads(re.search(r'<script id="ledger-data" type="application/json">(.*?)</script>',html,re.S)[1])['years']}==set(records)
print(f'PASS: {len(urls)} canonical URLs, metadata, schema, links, {9*len(records)} CSV records and reconciled totals; static rows; JS syntax; sitemap; dynamic year registry.')
