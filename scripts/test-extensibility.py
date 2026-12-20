"""A third fiscal year is a synthetic, isolated test only, never a published record."""
from pathlib import Path
from tempfile import TemporaryDirectory
import copy,json,shutil,subprocess,sys
from ledger import ROOT,load_ledger
_,base=load_ledger()
with TemporaryDirectory(prefix='ledger-fixture-') as tmp:
    target=Path(tmp)/'repo'
    shutil.copytree(ROOT,target,ignore=shutil.ignore_patterns('__pycache__','.git','node_modules'))
    y=max(base)+1
    fixture=copy.deepcopy(base[max(base)])
    fixture['year']=y
    fixture['verified_on']=f'{y+1}-06-01'
    path=target/'data/years'/f'{y}.json'
    path.write_text(json.dumps(fixture,ensure_ascii=False))
    subprocess.run([sys.executable,str(target/'scripts/build-seo.py')],check=True)
    subprocess.run([sys.executable,str(target/'scripts/test-seo.py')],check=True)
    assert (target/'dist'/f'butce-{y}.html').is_file()
    assert (target/'dist'/f'izmir-butce-{y}.csv').is_file()
    assert f'<option value="{y}" selected>' in (target/'dist/index.html').read_text()
    for label,change in [('non-reconciled totals',lambda r:r['expected_totals'].__setitem__('actual',0)),('duplicate code',lambda r:r['rows'][1].__setitem__('code','01')),('unverified year',lambda r:r.__setitem__('status','pending')),('missing source',lambda r:r['sources'].pop('03'))]:
        bad=copy.deepcopy(fixture);change(bad);path.write_text(json.dumps(bad))
        try:load_ledger(target)
        except ValueError:pass
        else:raise AssertionError('Bad input accepted: '+label)
print('PASS: isolated future-year build and four invalid-data rejection checks; fixture never published.')
