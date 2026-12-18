from functools import lru_cache
from sqlalchemy import create_engine, text
from fastapi import HTTPException
from app.core.config import Settings
@lru_cache
def engine():
    url=Settings().database_url
    if not url: raise HTTPException(503,"Database is not configured.")
    return create_engine(url,pool_pre_ping=True, pool_size=5, max_overflow=3, pool_timeout=4,
                         connect_args={"connect_timeout": 5, "options": "-c statement_timeout=15000 -c lock_timeout=4000"})
def health():
    with engine().connect() as c: c.execute(text("SELECT 1"))
    return {"status":"ok","database":"postgresql"}
