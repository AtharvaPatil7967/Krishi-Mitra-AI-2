"""Create/use isolated test DB; never run rollback on the development database."""
import sys,subprocess,os
from pathlib import Path
from uuid import uuid4
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from sqlalchemy import create_engine,text
from sqlalchemy.engine import make_url
from app.core.config import Settings
from app.core.loopback import install as deny_external

deny_external()
url=make_url(Settings().database_url)
test_url=url.set(database='krishi_stage3_test')
if url.database == test_url.database:
    raise SystemExit('Development and disposable test databases must differ.')
with create_engine(url.set(database='postgres'),isolation_level='AUTOCOMMIT',connect_args={'connect_timeout':5}).connect() as c:
    if not c.scalar(text("SELECT 1 FROM pg_database WHERE datname='krishi_stage3_test'")):c.execute(text('CREATE DATABASE krishi_stage3_test'))
env={**os.environ,'LLM_PROVIDER':'disabled','LLM_DAILY_REQUESTS':'0','KM_TEST_DATABASE_URL':test_url.render_as_string(hide_password=False)}
private=Path(__file__).resolve().parents[1]/".local/staging/pytest-postgres"
private.mkdir(parents=True,exist_ok=True)
case_dir=private/uuid4().hex
raise SystemExit(subprocess.call([sys.executable,'-m','pytest','-c','backend/pytest.ini','backend/tests','-v',
    '--basetemp',str(case_dir),'-o','faulthandler_timeout=20'],env=env))
