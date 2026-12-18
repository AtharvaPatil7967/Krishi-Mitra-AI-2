"""Process-local admission, bounded request intake and privacy-safe diagnostics."""

import asyncio
import logging
from collections import deque
from threading import BoundedSemaphore, Lock
from time import monotonic
from uuid import uuid4

from starlette.datastructures import Headers, MutableHeaders
from starlette.responses import JSONResponse

log = logging.getLogger(__name__)
JSON_LIMIT = 64 * 1024
UPLOAD_LIMIT = 5 * 1024 * 1024 + 65536


class Admission:
    def __init__(self, concurrency=16, requests_per_minute=600):
        self.slots = BoundedSemaphore(concurrency)
        self.maximum = requests_per_minute
        self.arrivals = deque()
        self.lock = Lock()

    def enter(self):
        now = monotonic()
        with self.lock:
            while self.arrivals and self.arrivals[0] <= now - 60:
                self.arrivals.popleft()
            if len(self.arrivals) >= self.maximum or not self.slots.acquire(blocking=False):
                return False
            self.arrivals.append(now)
            return True


class Boundary:
    def __init__(self, app, settings, admission, totals):
        self.app = app
        self.settings = settings
        self.admission = admission
        self.totals = totals
        self.lock = Lock()

    async def __call__(self, scope, receive, send):
        if scope['type'] != 'http':
            return await self.app(scope, receive, send)

        started = monotonic()
        request_id = uuid4()
        scope.setdefault('state', {})['request_id'] = request_id
        headers = Headers(scope=scope)
        path = scope['path']
        api = path.startswith('/api/v1/')
        status = 500
        sent = False
        admitted = False

        async def respond(message):
            nonlocal status, sent
            if message['type'] == 'http.response.start':
                sent = True
                status = message['status']
                fields = MutableHeaders(scope=message)
                fields['X-Request-ID'] = str(request_id)
                fields['X-Content-Type-Options'] = 'nosniff'
                fields['Referrer-Policy'] = 'no-referrer'
                fields['X-Frame-Options'] = 'DENY'
                fields['Permissions-Policy'] = 'camera=(), microphone=(), geolocation=(), payment=()'
                if not api and path in ('/', '/index.html'):
                    fields['Content-Security-Policy'] = ("default-src 'self'; base-uri 'none'; object-src 'none'; "
                        "frame-ancestors 'none'; form-action 'self'; img-src 'self' blob: data:; style-src 'self' 'unsafe-inline'")
                if api:
                    fields['Cache-Control'] = 'no-store'
                    fields['Content-Security-Policy'] = "default-src 'none'; frame-ancestors 'none'"
            await send(message)

        async def reject(code, description):
            error_headers = {'Retry-After': '1'} if code == 429 else {}
            origin = headers.get('origin')
            if origin in self.settings.cors_origins:
                error_headers.update({'Access-Control-Allow-Origin': origin, 'Vary': 'Origin'})
                if path.startswith('/api/v1/farm/'):
                    error_headers['Access-Control-Allow-Credentials'] = 'true'
            response = JSONResponse({
                'status': 'error', 'request_id': str(request_id),
                'error': {'code': f'HTTP_{code}', 'message': description, 'fields': []},
            }, status_code=code, headers=error_headers)
            await response(scope, receive, respond)

        try:
            host = headers.get('host', '').lower()
            name, colon, port = host.partition(':')
            allowed = name in self.settings.trusted_hosts or (
                name == 'testserver' and scope.get('client', (None,))[0] == 'testclient'
            )
            if len(headers.getlist('host')) != 1 or not allowed or (colon and not port.isdigit()):
                return await reject(400, 'Unrecognized request host.')
            if len(scope['query_string']) > 8192:
                return await reject(414, 'Query is too long.')
            if api:
                admitted = self.admission.enter()
                if not admitted:
                    return await reject(429, 'Request capacity reached. Retry shortly.')
            if scope['method'] in ('POST', 'PUT'):
                upload = path.rstrip('/') == '/api/v1/disease/predict' or (
                    path.startswith('/api/v1/farm/environment/') and path.rstrip('/').endswith('/observations/with-photo'))
                limit = UPLOAD_LIMIT if upload else JSON_LIMIT
                media = headers.get('content-type', '').split(';', 1)[0].strip().lower()
                expected = 'multipart/form-data' if upload else 'application/json'
                if media != expected or headers.get('content-encoding', 'identity') != 'identity':
                    return await reject(415, 'Unsupported request content type or encoding.')
                length = headers.get('content-length')
                if length is not None:
                    if not length.isascii() or not length.isdigit() or len(length) > 15:
                        return await reject(400, 'Invalid request length.')
                    if int(length) > limit:
                        return await reject(413, 'Request body exceeds the size limit.')
                body = bytearray()
                try:
                    async with asyncio.timeout(12):
                        while True:
                            event = await receive()
                            if event['type'] == 'http.disconnect':
                                return
                            chunk = event.get('body', b'')
                            if len(body) + len(chunk) > limit:
                                return await reject(413, 'Request body exceeds the size limit.')
                            body.extend(chunk)
                            if not event.get('more_body'):
                                break
                except TimeoutError:
                    return await reject(408, 'Request upload timed out.')
                consumed = False

                async def buffered():
                    nonlocal consumed
                    if consumed:
                        return await receive()
                    consumed = True
                    return {'type': 'http.request', 'body': bytes(body), 'more_body': False}

                await self.app(scope, buffered, respond)
            else:
                await self.app(scope, receive, respond)
        except Exception as exc:
            if sent:
                raise
            log.error('request_failed id=%s category=%s', request_id, type(exc).__name__)
            await reject(500, 'The service could not complete this request.')
        finally:
            if admitted:
                self.admission.slots.release()
            elapsed = int((monotonic() - started) * 1000)
            with self.lock:
                self.totals['requests'] += 1
                self.totals['errors'] += int(status >= 400)
                self.totals['duration_ms'] += elapsed
                self.totals['rejected_capacity'] += int(status == 429)
            action = {'/api/v1/farm/auth/login':'login','/api/v1/farm/auth/logout':'logout',
                      '/api/v1/farm/auth/register':'registration','/api/v1/farm/account/security':'account_security'}.get(path)
            if action or status in (401,403,429):
                logging.getLogger('security.audit').info('event=%s id=%s status=%d',
                    'rate_limit' if status==429 else action or 'access_denied',request_id,status)
            log.info('request id=%s status=%d duration_ms=%d', request_id, status, elapsed)
