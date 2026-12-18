"""Verify the sealed K6 database and restore its authenticated dump in RAM only."""
import hashlib, io, json, re, sys, time, zipfile
from pathlib import Path
from k6_runtime import K, k
from secure_backup import transform

L=K.with_name("phase-l0")


def fingerprints(sql):
    tables=sql("""SELECT schemaname||'.'||tablename FROM pg_tables
        WHERE schemaname NOT LIKE 'pg_%' AND schemaname<>'information_schema' ORDER BY 1""").decode().splitlines()
    if len(tables)!=39 or not all(re.fullmatch(r'[a-z_0-9]+[.][a-z_0-9]+',t) for t in tables):
        raise ValueError("Unexpected catalog")
    selects=[f"SELECT '{t}',count(*),coalesce(md5(string_agg(md5(to_jsonb(t)::text),',' ORDER BY md5(to_jsonb(t)::text))),'empty') FROM {t} t" for t in tables]
    rows=sql(' UNION ALL '.join(selects)).decode().splitlines()
    return {name:[int(n),digest] for name,n,digest in [row.split('|') for row in rows]}


def restore():
    record=k.data['archive']
    key=record['backup_id']
    archive=k.work/(key+'.kmbackup')
    assert k.sha(archive)==record['archive_sha256']
    with zipfile.ZipFile(io.BytesIO(transform('open',key,archive.read_bytes()))) as z:
        meta=json.loads(z.read('manifest.json'))
        assert meta['id']==key and meta['revision']=='0008' and len(meta['files'])==303
        assert all(hashlib.sha256(z.read(n)).hexdigest()==v['sha256'] for n,v in meta['files'].items())
        dump=z.read('database.dump')
        assert hashlib.sha256(dump).hexdigest()==record['sha256']
    image=k.read(K/'database-image.json')['id']
    # Private socket inside an ephemeral tmpfs. No ports, bind mounts or persistent volumes.
    script="""set -eu
    initdb -U km_admin --auth-local=trust --auth-host=reject --encoding=UTF8 --locale=C >/dev/null
    exec postgres -k /tmp -h ''"""
    cid=k.docker('run','-d','--rm','--pull','never','--network','none','--user','postgres',
        '--cap-drop','ALL','--security-opt','no-new-privileges','--memory','700m','--cpus','1','--read-only',
        '--tmpfs','/var/lib/postgresql/data:rw,nosuid,nodev,size=384m,uid=999,gid=999,mode=0700',
        '--tmpfs','/tmp:rw,nosuid,nodev,size=32m','--entrypoint','sh',image,'-ec',script).decode().strip()
    assert re.fullmatch('[a-f0-9]{64}',cid)
    def query(s):
        return k.docker('exec',cid,'psql','-X','-At','-v','ON_ERROR_STOP=1','-U','km_admin','-h','/tmp','-d','postgres','-c',s)
    try:
        k.docker('exec',cid,'sh','-ec','for i in $(seq 1 45); do pg_isready -h /tmp -U km_admin -d postgres && exit 0; sleep 1; done; exit 1')
        assert query('SELECT system_identifier FROM pg_control_system()').decode().strip() not in (k.PROTECTED,k.data['identity'])
        query(';'.join('CREATE ROLE '+n+' NOLOGIN' for n in ('km_mandi_migration','km_mandi_reviewer','km_mandi_collector','km_mandi_publisher','km_mandi_backup','km_runtime')))
        k.docker('exec','-i',cid,'pg_restore','-U','km_admin','-h','/tmp','-d','postgres','--single-transaction','--exit-on-error',payload=dump)
        assert query('SELECT version_num FROM alembic_version').strip()==b'0008'
        return fingerprints(query)
    finally:
        if k.docker('ps','-q','--filter','id='+cid).strip():
            k.docker('stop','-t','20',cid)


def verify(mode):
    if not __debug__ or mode not in ('before','restore','restart','after'):
        raise ValueError("Unsupported mode")
    target=L/(mode+'.json')
    if target.exists():raise FileExistsError("Retain previous evidence")
    k.init()
    k.identity()
    assert k.data['default_gateway'] and (k.work/'restricted').exists()
    assert k.sql('SELECT version_num FROM alembic_version').strip()==b'0008'
    baseline=k.read(k.work/'scope.json')['fingerprints']
    if mode=='restore':
        saved=restore()
        assert saved==baseline
        k.save(target,dict(verified_tables=len(saved),archive=k.data['archive']['archive_sha256']))
        print('Isolated restore matched',len(saved))
        return
    if mode=='restart':
        assert k.read(L/'restore.json')['verified_tables']==39
        assert fingerprints(k.sql)==k.read(L/'before.json')['tables']
        k.compose('restart','api','gateway')
        for service in ('api','gateway'): k.wait(service)
        from k5b_tunnel import tunnel
        results={}
        previous=k.record
        try:
            # Keep all K6 results immutable. Capture new probe results here.
            k.record=lambda **values:results.update(values)
            with tunnel(k.CLI,k.ENV,k.container('api')):
                k.probe()
        finally:
            k.record=previous
        assert results['browser'] and results['forecast_gate'] and results['vision_inference']
        k.save(L/'smoke.json',results)
    for service in ('api','gateway','database'):
        obj=k.info(k.container(service))
        assert obj['State']['Health']['Status']=='healthy' and obj['Image']==k.data['runtime'][service]['image']
    assert k.curl('/api/v1/health/database')==200
    tables=fingerprints(k.sql)
    changed=sorted(t for t in set(baseline)|set(tables) if tables.get(t)!=baseline.get(t))
    print("Difference from pre-login K6 restore point",changed,flush=True)
    assert not set(changed)-{'farm_state.sessions'}
    assert tables['public.price_observations'][0]==35479 and tables['farm_environment.observations'][0]==1
    if mode!='before':
        assert tables==k.read(L/'before.json')['tables']
    k.save(target,dict(tables=tables,revision='0008',health=200,changes=changed))
    print(mode,len(tables),'tables',flush=True)


if __name__=='__main__':verify(sys.argv[1])

