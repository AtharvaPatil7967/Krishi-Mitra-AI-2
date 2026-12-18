"""Check all non-system tables and 0008 privacy fields before any recovered login."""
from k5c_runtime import k,C
import json,re,sys
def collect():
    k.init(recovery='--restored' in sys.argv)
    k.identity()
    assert k.data['revision']=='0008'
    if '--session' in sys.argv:
        assert not k.data['restore'] and not (k.work/'before.json').exists()
        if k.sql("SELECT count(*) FROM farm_state.sessions").strip()==b'0':
            from k5b_tunnel import tunnel
            from security_checks import call
            with tunnel(k.CLI,k.ENV,k.container('api')), k.session() as client:
                call(client,'/auth/login',k.read(k.work/'owner.private'))
                assert call(client,'/account/security')['active_sessions']==1
                # No cookie is persisted on the host. The synthetic record tests 0008 restoration.
    tables=k.sql("""SELECT schemaname||'.'||tablename FROM pg_tables
        WHERE schemaname NOT LIKE 'pg_%' AND schemaname<>'information_schema' ORDER BY 1""").decode().splitlines()
    assert all(re.fullmatch('[a-z_0-9]+[.][a-z_0-9]+',t) for t in tables)
    subset=k.snapshot()
    assert set(subset)<=set(tables)
    # Table and column identifiers are generated from the disposable database catalog only.
    selects=[f"SELECT '{t}',count(*),coalesce(md5(string_agg(md5(to_jsonb(t)::text),',' ORDER BY md5(to_jsonb(t)::text))),'empty') FROM {t} t" for t in tables]
    rows=k.sql(' UNION ALL '.join(selects)).decode().splitlines()
    fingerprints={name:[int(n),digest] for name,n,digest in [row.split('|') for row in rows]}
    assert len(fingerprints)==len(tables)
    privacy=k.sql("""SELECT count(password_changed_at),count(deletion_requested_at),
        count(*) FILTER(WHERE password_hash LIKE 'scrypt-v1:%'),
        (SELECT count(last_seen) FROM farm_state.sessions),
        (SELECT count(photo) FROM farm_environment.observations)
        FROM farm_state.accounts""").decode().strip().split('|')
    print('Security row counts',privacy,flush=True)
    assert all(int(v)>0 for v in privacy)
    binary=k.sql("""SELECT table_schema||'.'||table_name||'.'||column_name FROM information_schema.columns
        WHERE table_schema NOT LIKE 'pg_%' AND data_type='bytea' ORDER BY 1""").decode().splitlines()
    out=dict(fingerprints=dict(sorted(fingerprints.items())),prior_subset=sorted(subset),privacy=privacy,binary=binary)
    if k.data['restore']:assert out==k.read(k.primary()/'scope.json')
    k.save(k.work/'scope.json',out)
    print('Verified tables',len(tables),'selected',len(subset),'binary',binary,'restored',k.data['restore'])
if __name__=='__main__':collect()

