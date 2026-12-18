"""Read-only target check. Never migrates, restores, starts or deploys services."""
from pathlib import Path
import re
import psycopg
from sqlalchemy.engine import make_url

PROTECTED='7708424738918446024'


def inspect(url,expected):
    if not re.fullmatch('[0-9]{16,20}',expected) or expected==PROTECTED:
        raise ValueError('Unapproved cluster identity')
    if (url.drivername,url.host,url.port,url.database,url.username)!=(
        'postgresql+psycopg','127.0.0.1',55439,'km_rehearsal','km_runtime') or url.query or not url.password:
        raise ValueError('Unexpected target')
    with psycopg.connect(host=url.host,port=url.port,dbname=url.database,user=url.username,
                         password=url.password,connect_timeout=4,options='-c default_transaction_read_only=on -c statement_timeout=5000') as db:
        observed=db.execute("""SELECT current_database(),inet_server_port(),current_user,system_identifier::text,
                version_num FROM pg_control_system() CROSS JOIN alembic_version""").fetchall()
        if observed!=[('km_rehearsal',55439,'km_runtime',expected,'0008')]:
            raise ValueError('Database identity, role or schema mismatch')
        safe=db.execute("""SELECT NOT(rolsuper OR rolbypassrls OR rolcreatedb OR rolcreaterole OR
            has_table_privilege(current_user,'farm_state.accounts','SELECT') OR
            has_table_privilege(current_user,'farm_state.sessions','SELECT') OR
            has_table_privilege(current_user,'farm_environment.damage_events','UPDATE') OR
            has_schema_privilege(current_user,'public','CREATE'))
            FROM pg_roles WHERE rolname=current_user""").fetchone()
        if safe!=(True,):
            raise ValueError('Unexpected privileges')
        for table in ('farm_environment.observations','farm_environment.damage_events','farm_finance.sales'):
            if not db.execute('SELECT row_security_active(%s::regclass)',(table,)).fetchone()[0]:
                raise ValueError('Owner filtering missing')


if __name__=='__main__':
    import sys
    try:
        inspect(make_url(Path(sys.argv[1]).read_text().strip()),sys.argv[2])
    except Exception as exc:
        raise SystemExit('Staging target refused: '+type(exc).__name__) from None
    print('Restricted disposable target verified. Promotion still requires approval.')

