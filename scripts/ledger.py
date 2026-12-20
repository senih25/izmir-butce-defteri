"""Strict publication boundary: only reconciled, source-backed complete years."""
from pathlib import Path
import json
from datetime import date
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1]
FIELDS=('initial','net','actual','unused')
CODES=tuple(f'{n:02d}' for n in range(1,10))
CATALOGS=[
 ('https://acikveri.bizizmir.com/tr/dataset/izmir-buyuksehir-belediyesi-mali-yili-butceleri','Mali yılı bütçe kitapları'),
 ('https://acikveri.bizizmir.com/tr/dataset/izmir-buyuksehir-belediyesi-mali-yili-kesin-hesaplari','Mali yılı kesin hesapları')]
def require(condition,message):
    if not condition: raise ValueError(message)
def read_json(p):
    return json.loads(p.read_text(encoding='utf-8'))
def load_ledger(root=ROOT):
    cats=read_json(root/'data/categories.json')
    require(tuple(cats)==CODES and all(isinstance(v,str) and v.strip() for v in cats.values()),'Invalid categories')
    years={}
    for p in sorted((root/'data/years').glob('*.json')):
        y=read_json(p); yr=y['year']
        require(type(yr) is int and 2000<=yr<=9999 and p.stem==str(yr),f'{p}: year identity')
        require(y['schema_version']==1 and y['status']=='verified' and y['currency']=='TRY' and y['unit']=='kurus',f'{yr}: complete verified TRY cents only')
        require(date.fromisoformat(y['verified_on']).year>=yr,f'{yr}: verification date')
        rows=y['rows']
        require([r['code'] for r in rows]==list(CODES),f'{yr}: nine distinct ordered codes')
        for row in rows:
            require(set(row)=={'code',*FIELDS},f'{yr}: row schema')
            require(all(type(row[k]) is int and 0<=row[k]<=2**53-1 for k in FIELDS),f'{yr}: nonnegative safe integer cents')
            require(row['net']-row['actual']==row['unused'],f'{yr}/{row["code"]}: net - actual != unused')
        totals=y['expected_totals']
        require(set(totals)==set(FIELDS) and all(type(totals[k]) is int and totals[k]<=2**53-1 and totals[k]==sum(r[k] for r in rows) for k in FIELDS),f'{yr}: official control totals differ')
        require(set(y['sources'])=={'00',*CODES},f'{yr}: missing evidence')
        for code,entries in y['sources'].items():
            require(len(entries)==3,f'{yr}/{code}: need budget, net/actual and final source')
            for url,label in entries:
                u=urlsplit(url)
                require(u.scheme=='https' and u.hostname in {'www.izmir.bel.tr','izmir.bel.tr','acikveri.bizizmir.com'} and not u.username and not u.password and not u.port and isinstance(label,str) and label.strip(),f'{yr}/{code}: invalid official source')
        years[yr]=y
    require(len(years)>=2,'At least two verified fiscal years required')
    return cats,years
if __name__=='__main__':
    _,years=load_ledger()
    print('PASS: reconciled source-backed years: '+', '.join(map(str,years)))
