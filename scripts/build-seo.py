"""Generate the complete static ledger from independently validated fiscal-year files."""
from pathlib import Path
from html import escape as e
from decimal import Decimal, ROUND_HALF_UP
import csv, json, re
from ledger import load_ledger, CATALOGS
from xml.etree.ElementTree import Element, SubElement, indent, tostring

ROOT=Path(__file__).resolve().parents[1]
DIST=ROOT/'dist'
INDEX=DIST/'index.html'
BASE='https://izmirbutce.senihbayankulu.com'
NAME='İzmir Bütçe Gerçekleşme Defteri'
names,records=load_ledger()
years=sorted(records)
latest=years[-1]
earliest=years[0]
previous=years[-2]
MODIFIED=max(r['verified_on'] for r in records.values())
DESCRIPTION=f'İzmir Büyükşehir Belediyesi’nin {earliest}–{latest} doğrulanmış gider bütçeleri, gerçekleşme oranları, kaynak belgeleri ve yeni mali yıllara açık yaşayan arşivi.'
text=(ROOT/'src/index.template.html').read_text()
data={y:[(r['code'],names[r['code']],r['initial'],r['net'],r['actual'],r['unused']) for r in rec['rows']] for y,rec in records.items()}
def totals(y):
    return ('00','Belediye geneli',*(sum(r[k] for r in data[y]) for k in range(2,6)))
def amount(n):
    return f'{Decimal(n)/100:,.2f}'.replace(',','@').replace('.',',').replace('@','.')+' TL'
def rate(r): return Decimal(r[4])*100/Decimal(r[3]) if r[3] else None
def percent(n):return '— (net ödenek sıfır)' if n is None else '%'+str(n.quantize(Decimal('.01'),rounding=ROUND_HALF_UP)).replace('.',',')
def points(n):return '—' if n is None else f'{n:+.2f}'.replace('.',',')+' yüzde puan'
def signed(n):return ('+' if n>0 else '')+amount(n)
catalogs=CATALOGS
scope='Yalnız İzmir Büyükşehir Belediyesi’nin ekonomik gider sınıflandırmasının birinci düzeyini kapsar. ESHOT ve İZSU ayrı bütçelerdir. Gelir, borç stoku, ilçe kırılımı ve maliyet etkinliği bu kapsamda değildir. Tutarlar nominal TL’dir; enflasyona göre düzeltilmemiştir.'
method='Gerçekleşme oranı = gerçekleşen gider ÷ yıl sonu net ödenek × 100. İptal edilen ödenek = yıl sonu net ödenek − gerçekleşen gider. İptal edilen ödenek tek başına nakit fazlası, tasarruf veya israf anlamına gelmez.'
independent='Bağımsız açık veri çalışmasıdır; İzmir Büyükşehir Belediyesi’nin resmî sitesi değildir. Verilerin kaynak kurumu İzmir Büyükşehir Belediyesi’dir.'
slugs={'01':'personel-giderleri','02':'sosyal-guvenlik-primi','03':'mal-ve-hizmet-alimlari','04':'faiz-giderleri','05':'cari-transferler','06':'sermaye-giderleri','07':'sermaye-transferleri','08':'borc-verme','09':'yedek-odenekler'}
url_year=lambda y:f'/butce-{y}'
url_code=lambda c:f'/gider-{slugs[c]}'
routes=['/',*[url_year(y) for y in years],*[url_code(c) for c in slugs],'/kaynaklar-ve-yontem']
def source_links(y,c='00'):
    return records[y]['sources'][c]
def year_links():
    return ' · '.join(f'<a href="{url_year(y)}">{y} bütçesi</a>' for y in years)
def links(entries):return '<ul>'+''.join(f'<li><a href="{e(h)}">{e(t)}</a></li>' for h,t in entries)+'</ul>'
def jsonld(o):return '<script type="application/ld+json">'+json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+'</script>'
def metadata(title,description,path,type_='website'):
    absolute=BASE+path
    return f'<title>{e(title)}</title>\n<meta name="description" content="{e(description)}">\n<link rel="canonical" href="{absolute}">\n<link rel="alternate" hreflang="tr" href="{absolute}">\n<link rel="icon" type="image/svg+xml" href="/favicon.svg">\n<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">\n<meta property="og:type" content="{type_}">\n<meta property="og:locale" content="tr_TR">\n<meta property="og:site_name" content="{NAME}">\n<meta property="og:title" content="{e(title)}">\n<meta property="og:description" content="{e(description)}">\n<meta property="og:url" content="{absolute}">\n<meta name="twitter:card" content="summary">\n<meta name="twitter:title" content="{e(title)}">\n<meta name="twitter:description" content="{e(description)}">\n<meta name="theme-color" content="#132f2a">'
def page_schema(path,title,description,extra=None):
    page={'@type':'WebPage','@id':BASE+path+'#page','url':BASE+path,'name':title,'description':description,'inLanguage':'tr-TR','dateModified':MODIFIED,'isPartOf':{'@id':BASE+'/#website'},'about':{'@type':'GovernmentOrganization','name':'İzmir Büyükşehir Belediyesi','url':'https://www.izmir.bel.tr/'},'spatialCoverage':{'@type':'Place','name':'İzmir, Türkiye'}}
    graph=[{'@type':'WebSite','@id':BASE+'/#website','url':BASE+'/','name':NAME,'inLanguage':'tr-TR','description':DESCRIPTION},page]
    if path!='/':
        graph.append({'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Ana defter','item':BASE+'/'},{'@type':'ListItem','position':2,'name':title,'item':BASE+path}]})
    if extra:graph.append(extra);page['mainEntity']={'@id':extra['@id']}
    return jsonld({'@context':'https://schema.org','@graph':graph})
CSS='''*{box-sizing:border-box}body{margin:0;background:#f5f5f0;color:#172e29;font:16px/1.6 system-ui,sans-serif}a{color:#006752;text-underline-offset:3px}a:focus-visible{outline:3px solid #a86d12;outline-offset:3px}header{background:#132f2a;color:#fff;padding:18px 0}header a{color:#dff5a8;font-weight:700}nav{display:flex;flex-wrap:wrap;gap:12px 20px;margin-top:10px}.wrap{width:min(1050px,calc(100% - 32px));margin:auto}main{padding:32px 0 52px}h1{font-size:clamp(2rem,5vw,3.25rem);letter-spacing:-.05em;line-height:1.13;margin:12px 0}h2{margin:30px 0 10px;font-size:1.45rem}p{max-width:80ch}.panel{background:#fffefa;border:1px solid #d9e0d7;border-radius:14px;padding:18px;margin:18px 0}.summary{border-left:5px solid #006752}.muted,footer{color:#536a62}.tablewrap{overflow:auto}table{min-width:690px;border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}th,td{text-align:left;padding:10px;border-bottom:1px solid #d9e0d7}td{text-align:right;white-space:nowrap}caption{text-align:left;font-weight:700;margin-bottom:10px}footer{border-top:1px solid #d9e0d7;padding:20px 0}.skip{position:absolute;top:-100px}.skip:focus{top:5px;background:white;padding:10px}li+li{margin-top:5px}.pill{display:inline-block;background:#e2f3b5;padding:8px 13px;border-radius:8px;font-weight:700}'''
def shell(path,title,desc,body,extra=None):
    return f'<!doctype html>\n<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n{metadata(title,desc,path)}\n{page_schema(path,title,desc,extra)}\n<style>{CSS}</style></head><body><a class="skip" href="#main">İçeriğe geç</a><header><div class="wrap"><a href="/">{NAME}</a><nav aria-label="Ana bölümler">{year_links()}<a href="/kaynaklar-ve-yontem">Kaynaklar ve yöntem</a><a href="/#yillar">Etkileşimli karşılaştırma</a></nav></div></header><main id="main" class="wrap"><p class="muted"><a href="/">Ana defter</a> / {e(title)}</p><h1>{e(title)}</h1>{body}</main><footer><div class="wrap">{independent} · <a href="https://github.com/senih25/izmir-butce-defteri">Açık kaynak kod (MIT)</a></div></footer></body></html>'
def save(path,content):
    filename=path.lstrip('/')
    if '.' not in filename:filename+='.html'
    (DIST/filename).write_text(content)
def row_html(r,link=False):
    label=f'{r[0]} · {r[1]}' if r[0]!='00' else r[1]
    prefix=f'<a href="{url_code(r[0])}">{e(label)}</a>' if link and r[0]!='00' else e(label)
    return '<tr><th scope="row">'+prefix+'</th>'+''.join('<td>'+e(v)+'</td>' for v in [*(amount(x) for x in r[2:]),percent(rate(r))])+'</tr>'
def year_table(y):
    return '<div class="tablewrap" tabindex="0" role="region" aria-label="Bütçe gider tablosu"><table><caption>'+str(y)+' ekonomik giderleri · nominal TL</caption><thead><tr><th scope="col">Gider kalemi</th><th scope="col">Başlangıç</th><th scope="col">Net ödenek</th><th scope="col">Gerçekleşen gider</th><th scope="col">İptal edilen ödenek</th><th scope="col">Gerçekleşme oranı</th></tr></thead><tbody>'+''.join(row_html(r,True) for r in [totals(y),*data[y]])+'</tbody></table></div>'
def write_csv(y):
    p=DIST/f'izmir-butce-{y}.csv'
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['yil','ekonomik_kod','gider_kalemi','baslangic_try','net_try','gerceklesen_try','iptal_try','gerceklesme_yuzde','baslangic_kaynagi','net_ve_gider_kaynagi','iptal_kaynagi'])
        for r in data[y]:w.writerow([y,r[0],r[1],*[f'{Decimal(n)/100:.2f}' for n in r[2:]],f'{rate(r):.2f}' if rate(r) is not None else '',*[u for u,l in source_links(y,r[0])]])
for y in years:
    total=totals(y)
    title=f'İzmir Büyükşehir Belediyesi {y} Gider Bütçesi'
    desc=f'{y} yılı net ödenek {amount(total[3])}, gerçekleşen gider {amount(total[4])}. Dokuz ekonomik gider kalemi, kesin hesap ve resmî belgeler.'
    write_csv(y)
    srcs=source_links(y)
    dataset={'@type':'Dataset','@id':BASE+url_year(y)+'#dataset','name':title+' · Ekonomik sınıflandırma','description':f'{y} için 9 birinci düzey ekonomik gider kaleminin başlangıç, net, gerçekleşme ve iptal tutarları. {scope}','url':BASE+url_year(y),'inLanguage':'tr-TR','temporalCoverage':f'{y}-01-01/{y}-12-31','spatialCoverage':{'@type':'Place','name':'İzmir, Türkiye'},'creditText':'Kaynak: İzmir Büyükşehir Belediyesi. Bağımsız biçimlendirme ve yayın: İzmir Bütçe Gerçekleşme Defteri.','citation':[{'@type':'CreativeWork','url':h,'name':n} for h,n in srcs],'distribution':{'@type':'DataDownload','encodingFormat':'text/csv','contentUrl':BASE+f'/izmir-butce-{y}.csv'},'variableMeasured':[{'@type':'PropertyValue','name':n,'unitText':'TRY'} for n in ['Başlangıç ödeneği','Yıl sonu net ödenek','Gerçekleşen gider','İptal edilen ödenek']]}
    body=f'<p class="panel summary"><strong>{y} gerçekleşen bütçe gideri: {amount(total[4])}.</strong> Başlangıç ödeneği {amount(total[2])}, net ödenek {amount(total[3])}, gerçekleşme oranı {percent(rate(total))} ve iptal edilen ödenek {amount(total[5])}.</p><p>{scope}</p><a class="pill" href="/izmir-butce-{y}.csv" download>CSV verisini indir</a> <a href="/?yil={y}#arsiv">Etkileşimli defterde {y} yılını aç</a><h2>Ekonomik gider kalemleri</h2>{year_table(y)}<h2>Resmî kaynak belgeler</h2>{links(srcs)}<h2>Hesaplama yöntemi</h2><p>{method}</p><p>{year_links()} · <a href="/#kanit/{y}/00">Etkileşimli kaynak kartını aç</a></p>'
    save(url_year(y),shell(url_year(y),title,desc,body,dataset))
for c in slugs:
    rows=[next(r for r in data[y] if r[0]==c) for y in years]
    a,b=rows[-2:]
    title=f'İzmir {names[c]} · {earliest}–{latest} Bütçe Arşivi'
    desc=f'{names[c]}: {latest} gerçekleşen gider {amount(b[4])}; {previous} {amount(a[4])}. Tüm doğrulanmış yıllar ve resmî kaynaklar.'
    heading='<tr><th scope="col">Mali yıl</th><th scope="col">Başlangıç</th><th scope="col">Net ödenek</th><th scope="col">Gerçekleşen gider</th><th scope="col">İptal edilen ödenek</th><th scope="col">Oran</th></tr>'
    table_rows=''.join(f'<tr><th scope="row">{y}</th>'+''.join(f'<td>{e(v)}</td>' for v in [*(amount(x) for x in r[2:]),percent(rate(r))])+'</tr>' for y,r in zip(years,rows))
    summary=f'{names[c]} için gerçekleşen gider {previous}’te {amount(a[4])}, {latest}’te {amount(b[4])}; nominal fark {signed(b[4]-a[4])}.'
    body=f'<p class="panel summary"><strong>{e(summary)}</strong> Ekonomik kod: {c}.</p><p>{scope}</p><h2>Doğrulanmış mali yıllar</h2><div class="tablewrap" tabindex="0" role="region" aria-label="Yıllar arası karşılaştırma tablosu"><table><caption>{e(names[c])} · nominal TL</caption><thead>{heading}</thead><tbody>{table_rows}</tbody></table></div><p>{method}</p><p><a href="/#yillar">İstediğiniz iki yılı karşılaştırın</a></p>'
    for y in years:body+=f'<h2>{y} resmî kaynakları</h2>{links(source_links(y,c))}<p><a href="/#kanit/{y}/{c}">{y} etkileşimli kaynak kartını aç</a> · <a href="{url_year(y)}">{y} bütçesinin tamamı</a></p>'
    save(url_code(c),shell(url_code(c),title,desc,body))
faqs=[(f'{y} İzmir Büyükşehir Belediyesi bütçe gideri ne kadar?',f'{amount(totals(y)[4])}. Yıl sonu net ödenek {amount(totals(y)[3])} ve gerçekleşme oranı {percent(rate(totals(y)))}.') for y in years]
faqs += [('İptal edilen ödenek ne anlama gelir?',method),('Defter ESHOT ve İZSU bütçelerini içeriyor mu?','Hayır. Bu çalışma sadece İzmir Büyükşehir Belediyesi’nin kendi birinci düzey ekonomik gider sınıflandırmasını kapsar.'),('Tutarlar enflasyondan arındırıldı mı?','Hayır. Karşılaştırma nominal TL üzerinden yapılır; tek başına reel harcama değişimini göstermez.'),('Yeni mali yıllar ne zaman eklenir?','Resmî bütçe, faaliyet raporu ve kesin hesap belgeleri yayımlandığında kontrol edilir. Dokuz kalem, kaynaklar ve resmî kontrol toplamları doğrulandıktan sonra yeni dönem yayınlanır. Eksik dönemlerde gerçekleşme tutarı hesaplanmaz.')]
body=f'<p>{independent}</p><h2>Veri kapsamı</h2><p>{scope}</p><h2>Hesaplama ve doğrulama</h2><p>{method} Başlangıçtan net ödeneğe değişim = net − başlangıç. Dokuz kalemin tüm tutarları kuruş cinsinden tutulur. Toplamlar yıl bazında kontrol edilir; aynı gider alt seviyede yeniden sayılmaz.</p><h2 id="veri-guncelleme">Yaşayan veri arşivi ve güncelleme</h2><p>Son doğrulanmış mali yıl: <strong>{latest}</strong>. Yeni mali yıllar yayımlanan resmî kaynaklar takip edilerek arşive eklenir. Veri girişinde kaynak belgesi ve sayfası, dokuz ekonomik gider kalemi, başlangıç, net, gerçekleşme ve iptal tutarları ile bağımsız kontrol toplamları zorunludur. Doğrulama başarısızsa yayın derlemesi durur. Kesin hesabı doğrulanmamış yıllar arşivde gerçekleşmiş gider olarak gösterilmez. Yeni doğrulanan yıllar otomatik olarak yıl seçicilerine, karşılaştırmaya, CSV, kaynak kartlarına, yapılandırılmış veriye ve site haritasına eklenir.</p><p>Veri düzeltmeleri ve kaynak önerileri için <a href="https://github.com/senih25/izmir-butce-defteri/issues">açık kaynak projesindeki bildirim kanalı</a> kullanılabilir. Kaynakların değerlendirilmesi editoryal kontrol gerektirir.</p>'
for y in years:body+=f'<h2>{y} kaynak belgeleri</h2><p>Veri kontrol tarihi: {records[y]["verified_on"]}</p>{links(source_links(y))}'
body+=f'<h2>Açık veri katalogları</h2>{links(catalogs)}<p><a href="https://acikveri.bizizmir.com/tr/license">Kaynak portalın lisans açıklaması</a>.</p><h2>Sık sorulan sorular</h2>'+''.join(f'<h3>{e(q)}</h3><p>{e(a)}</p>' for q,a in faqs)
save('/kaynaklar-ve-yontem',shell('/kaynaklar-ve-yontem','İzmir bütçe verileri: kaynaklar, yöntem ve sık sorulan sorular','İzmir bütçe verilerinin resmî kaynakları, kesin hesap belgeleri, veri güncelleme süreci, gerçekleşme oranı hesaplaması ve kapsam.',body))
# Homepage: preserve all interactive behavior and pre-render the core table and sources.
seo_head=metadata(f'{NAME} | {earliest}–{latest}',DESCRIPTION,'/')+'\n'+page_schema('/',NAME,DESCRIPTION)
def block_replace(t,identifier,content):
    a=f'<!-- SEO:{identifier}:start -->';b=f'<!-- SEO:{identifier}:end -->'
    return re.sub(re.escape(a)+r'.*?'+re.escape(b),lambda m:a+'\n'+content+'\n'+b,t,flags=re.S)
if '<!-- SEO:head:start -->' in text:text=block_replace(text,'head',seo_head)
else:text=re.sub(r'<title>.*?</title>\s*<meta name="description"[^>]*>',lambda m:'<!-- SEO:head:start -->\n'+seo_head+'\n<!-- SEO:head:end -->',text,count=1,flags=re.S)
archive=f'<p>Bu defter tek bir yılın raporu değildir. Yeni mali yıllar, belediyenin resmî belgeleri yayımlanıp doğrulandıkça arşive eklenir.</p><p><strong>Son doğrulanmış mali yıl: {latest}</strong> · {len(years)} doğrulanmış dönem · Son veri kontrolü: {MODIFIED}</p><p>{year_links()}</p><p class="notice"><strong>{latest+1} ve sonraki dönemler:</strong> Kesin hesap verileri doğrulanana kadar gerçekleşen tutarlar yayımlanmaz. Planlanan ödenek, gerçekleşen gider yerine kullanılmaz.</p>'
text=block_replace(text,'archive',archive)
links_home=f'<section class="panel separate" aria-labelledby="veri-sayfalari"><h2 id="veri-sayfalari">Bütçe verileri ve kalem analizleri</h2><p>{latest} gerçekleşen gider: {amount(totals(latest)[4])}; {previous}: {amount(totals(previous)[4])}. Karşılaştırma nominal TL üzerinden yapılır.</p><p><strong>Yıllık defter:</strong> {year_links()}</p><ul style="columns:auto 15rem">{"".join(f'<li><a href="{url_code(c)}">{e(names[c])}</a></li>' for c in slugs)}</ul><p><a href="/kaynaklar-ve-yontem">Kaynaklar, hesaplama yöntemi ve sık sorulan sorular</a></p></section>'
if '<!-- SEO:links:start -->' in text:text=block_replace(text,'links',links_home)
else:text=text.replace('<noscript>','<!-- SEO:links:start -->\n'+links_home+'\n<!-- SEO:links:end -->\n<noscript>',1)
prefill=''.join('<tr><td>'+e(r[0]+' · '+r[1])+'</td>'+''.join('<td>'+e(v)+'</td>' for v in [*(amount(n) for n in r[2:]),percent(rate(r))])+'</tr>' for r in data[latest])
text=re.sub(r'<tbody id="rows">.*?</tbody>',lambda m:'<tbody id="rows">'+prefill+'</tbody>',text,count=1,flags=re.S)
source_content=''.join(f'<li><a href="{e(h)}">{e(n)}</a></li>' for h,n in [*source_links(latest),*catalogs])
text=re.sub(r'<ul id="sources">.*?</ul>',lambda m:'<ul id="sources">'+source_content+'</ul>',text,count=1,flags=re.S)
for key,idx in [('initial',2),('net',3),('actual',4)]:
    val=totals(latest)[idx]
    compact=f'{Decimal(val)/100000000000:,.2f}'.replace(',','@').replace('.',',').replace('@','.')+' mlr TL'
    text=re.sub(r'(id="k-'+key+r'">).*?(</strong>)',lambda m:m[1]+compact+m[2],text,count=1)
    text=re.sub(r'(id="f-'+key+r'">).*?(</span>)',lambda m:m[1]+amount(val)+m[2],text,count=1)
text=re.sub(r'(id="k-rate">).*?(</strong>)',lambda m:m[1]+percent(rate(totals(latest)))+m[2],text,count=1)
text=re.sub(r'(id="stamp-year">).*?(</strong>)',lambda m:m[1]+str(latest)+m[2],text,count=1)
for selector,default in [('active-year',latest),('year-left',previous),('year-right',latest),('proof-year',latest)]:
    options=''.join(f'<option value="{y}"'+(' selected' if y==default else '')+f'>{y}</option>' for y in reversed(years))
    text=re.sub(r'(<select id="'+selector+r'">).*?(</select>)',lambda m:m[1]+options+m[2],text,count=1,flags=re.S)
ledger_json=json.dumps({'categories':names,'years':records,'catalogs':catalogs},ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
text=text.replace('<!-- LEDGER:DATA -->','<script id="ledger-data" type="application/json">'+ledger_json+'</script>')
INDEX.write_text(text)
# Crawlable URLs only; all sitemap members correspond to real, individually accessible files.
root=Element('urlset',{'xmlns':'http://www.sitemaps.org/schemas/sitemap/0.9'})
for path in routes:
    u=SubElement(root,'url');SubElement(u,'loc').text=BASE+path;SubElement(u,'lastmod').text=MODIFIED
indent(root)
(DIST/'sitemap.xml').write_bytes(b'<?xml version="1.0" encoding="UTF-8"?>\n'+tostring(root,encoding='utf-8'))
save('/robots.txt',f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n')
# Stable favicon for every generated HTML route.
save('/favicon.svg', '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="48" height="48"><rect width="48" height="48" rx="10" fill="#132f2a"/><path d="M8 37h32M12 32h6V21h-6zm9 0h6V12h-6zm9 0h6V17h-6z" fill="none" stroke="#dff5a8" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/></svg>')
# Optional plain-text navigation for clients that choose to consume llms.txt. No ranking claim.
llms=f'# {NAME}\n\n> {DESCRIPTION}\n\n{independent} {scope}\n\n## Yıllık bütçeler\n'+''.join(f'- [{y} bütçesi]({BASE+url_year(y)}): {amount(totals(y)[4])} gerçekleşen gider; kaynaklar ve CSV.\n' for y in years)+'\n## Kalemler\n'+''.join(f'- [{names[c]}]({BASE+url_code(c)})\n' for c in slugs)+f'\n## Metodoloji\n- [Kaynaklar ve yöntem]({BASE}/kaynaklar-ve-yontem): kapsam, hesaplama, resmî belge bağlantıları.\n\n{method}\n'
save('/llms.txt',llms)
print(f'{len(routes)} HTML URL, {len(years)} CSV, sitemap.xml, robots.txt ve llms.txt oluşturuldu.')
