"""Refresh public advisories only. Preserve K5C and use its pinned software inventory."""
import sys, shutil
import k5b_audit as audit
import k5b_runtime as runtime
import k5c_triage as triage
import k5c_fetch as fetch
from k5c_prepare import C
K=C.parent/'phase-k6'
D=C/'patched'
if __name__=='__main__':
    assert __debug__ and not (K/'triage.json').exists()
    assert runtime.read(K/'candidate-web.json')['parent']==runtime.read(D/'web-image.json')['id']
    for part in ('api','database'):
        assert runtime.read(K/(part+'-image.json'))==runtime.read(D/(part+'-image.json'))
    for path in [*D.glob('system-*.tsv'), D/'linux-installed.json', *C.glob('bulletin-*.json'),
                 C/'native-installed.json',C/'severity.json',C/'lock-test.log',C/'inventory/npm.json']:
        dest=K/path.relative_to(D if path.parent==D else C)
        dest.parent.mkdir(exist_ok=True)
        shutil.copyfile(path,dest)
    audit.LAB=runtime.LAB=fetch.C=triage.C=K
    audit.plan=runtime.read(K/'plan.json')
    if not (K/'kev.json').exists():
        fetch.get('kev.json','https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json')
    if not (K/'debian.json').exists():
        fetch.get('debian.json','https://security-tracker.debian.org/tracker/data/json')
    if not (K/'audit.json').exists():
        audit.run()
    triage.run()

