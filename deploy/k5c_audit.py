"""Use the existing paged OSV client with actual K.5C image inventory."""
import json
import k5b_audit as audit
from k5c_prepare import C
def read(name):return json.loads((C/name).read_text('utf-8-sig'))
if __name__=='__main__':
    if '--patched' in __import__('sys').argv:C=C/'patched'
    audit.LAB=C
    audit.plan=read('plan.json')
    npm={(p.split('node_modules/')[-1],x['version']) for p,x in audit.plan['npm'].items()}
    assert all((x['name'],x['version']) in npm for x in read('inventory/npm.json'))
    assert {p['name'].lower():p['version'] for p in read('linux-installed.json')}['filelock']=='4.3.0'
    audit.run()

