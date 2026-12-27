"""Loopback development identity and short-lived server-side sessions."""
from collections import deque
from contextlib import contextmanager
from functools import lru_cache
from hashlib import scrypt, sha256
from hmac import compare_digest
import re
from secrets import token_bytes, token_urlsafe
from threading import BoundedSemaphore, Lock
from time import monotonic

from fastapi import HTTPException, Request, Response
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import Settings

COOKIE = "km_farm_session"
COOKIE_PATH = "/api/v1/farm"
SESSION_SECONDS = 8 * 60 * 60
TOKEN = re.compile(r"[A-Za-z0-9_-]{43}")
HASH_SLOTS = BoundedSemaphore(2)
AUTH_LOCK = Lock()
ATTEMPTS = deque()
MAX_ATTEMPTS_PER_MINUTE = 20
LOOPBACK = frozenset({"127.0.0.1", "localhost", "::1"})


@lru_cache(maxsize=2)
def farm_engine(url):
    return create_engine(url, pool_pre_ping=True, pool_size=3, max_overflow=1, pool_timeout=3,
                         hide_parameters=True, connect_args={"connect_timeout": 4,
                         "options": "-c statement_timeout=6000 -c lock_timeout=3000"})


def sql(db, statement, **params):
    return db.execute(text(statement), params)


def local_settings(request):
    settings = request.app.state.settings
    if settings.managed_cloud:
        if request.url.hostname not in settings.trusted_hosts:
            raise HTTPException(403, "Unrecognized API host.")
    elif request.url.hostname not in LOOPBACK:
        raise HTTPException(403, "My Farm is available on this device only.")
    return settings


def mutation(request: Request):
    settings = local_settings(request)
    origin = request.headers.get("origin")
    allowed = set(settings.cors_origins)
    if not settings.managed_cloud:
        allowed.add(f"{request.url.scheme}://{request.url.netloc}")
    if origin not in allowed or request.headers.get("x-km-farm") != "1":
        raise HTTPException(403, "Refresh My Farm before sending changes.")


@contextmanager
def connection(request, *, authenticated=True, snapshot=False):
    settings = local_settings(request)
    url = settings.farm_database_url or settings.database_url
    if not url or (not settings.managed_cloud and make_url(url).host not in LOOPBACK):
        raise HTTPException(503, "My Farm database is unavailable.")
    try:
        with farm_engine(url).begin() as db:
            if snapshot:
                sql(db, "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
            role = sql(db, """SELECT rolsuper OR rolbypassrls OR rolcreaterole OR rolcreatedb
                    OR EXISTS (SELECT 1 FROM pg_namespace n WHERE n.nspname='farm_state'
                               AND pg_has_role(n.nspowner, 'MEMBER'))
                FROM pg_roles WHERE rolname=current_user""").scalar_one()
            if role:
                raise HTTPException(503, "My Farm requires a restricted database role.")
            digest = token_digest(request.cookies.get(COOKIE))
            sql(db, "SELECT set_config('km.farm_session', :token, true)", token=digest or "")
            if authenticated and (digest is None or sql(db, "SELECT farm_state.owner()").scalar() is None):
                raise HTTPException(401, "Sign in to open My Farm.")
            if authenticated and not snapshot and security_available(db):
                sql(db,"SELECT farm_state.touch_session()")
            yield db
    except SQLAlchemyError as error:
        if getattr(getattr(error, "orig", None), "sqlstate", None) in {"23505", "40001", "40P01"}:
            raise HTTPException(409, "A record already uses that name or the record changed. Refresh and try again.") from None
        raise HTTPException(503, "My Farm could not complete the database request. Please retry.") from None


def security_available(db):
    return sql(db, "SELECT to_regprocedure('farm_state.touch_session()') IS NOT NULL").scalar_one()


def token_digest(token):
    return sha256(token.encode("ascii")).hexdigest() if token and TOKEN.fullmatch(token) else None


def rate_limit(request=None, account=""):
    peer = request.client.host if request and request.client else "local"
    key = sha256(account.lower().encode()).digest()
    # Single-worker, loopback only. Both registration and login count against the same budget.
    with AUTH_LOCK:
        now = monotonic()
        while ATTEMPTS and ATTEMPTS[0][0] <= now - 60:
            ATTEMPTS.popleft()
        if (len(ATTEMPTS) >= MAX_ATTEMPTS_PER_MINUTE
                or sum(client == peer for _,client,_ in ATTEMPTS) >= 19
                or sum(identity == key for _,_,identity in ATTEMPTS) >= 12):
            raise HTTPException(429, "Too many account attempts. Try again in a minute.",
                                headers={"Retry-After":"60"})
        ATTEMPTS.append((now,peer,key))


def derive(password, salt):
    if not HASH_SLOTS.acquire(blocking=False):
        raise HTTPException(429, "Sign-in is busy. Try again shortly.")
    try:
        return scrypt(password.encode("utf-8"), salt=salt, n=2**16, r=8, p=2, maxmem=96*1024**2, dklen=32)
    finally:
        HASH_SLOTS.release()


def password_hash(password):
    salt = token_bytes(16)
    return f"scrypt-v1:{salt.hex()}:{derive(password,salt).hex()}"


def matches(password, stored):
    # Verify unknown accounts with the same work factor as known accounts.
    salt, expected = bytes(16), bytes(32)
    valid = stored is not None
    if valid:
        match = re.fullmatch(r"scrypt-v1:([0-9a-f]{32}):([0-9a-f]{64})", stored)
        valid = match is not None
        if match:
            salt, expected = (bytes.fromhex(part) for part in match.groups())
    equal = compare_digest(derive(password, salt), expected)
    return valid and equal


def set_session(response: Response, request: Request, token: str):
    response.set_cookie(COOKIE, token, max_age=SESSION_SECONDS, path=COOKIE_PATH,
                        secure=request.url.scheme=="https" or local_settings(request).farm_secure_cookie,
                        httponly=True, samesite="strict")


def clear_session(response: Response, request: Request):
    response.delete_cookie(COOKIE, path=COOKIE_PATH, httponly=True, samesite="strict",
                           secure=request.url.scheme=="https" or local_settings(request).farm_secure_cookie)
