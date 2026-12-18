import json
import time
from collections import deque
from threading import Lock

import httpx


class SourceError(Exception):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


SERVICE_URLS = {
    'https://api.open-meteo.com/v1/forecast',
    'https://archive-api.open-meteo.com/v1/archive',
    'https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070',
}
MAX_RESPONSE = 8 * 1024 * 1024
weather_attempts = deque()
attempt_lock = Lock()


def reserve_weather_attempt():
    now = time.monotonic()
    with attempt_lock:
        while weather_attempts and weather_attempts[0] <= now - 60:
            weather_attempts.popleft()
        if len(weather_attempts) >= 30:
            raise SourceError('LOCAL_PROVIDER_LIMIT')
        weather_attempts.append(now)


def get_json(url, params, client=None, sleep=time.sleep):
    owned = client is None
    if owned and url not in SERVICE_URLS:
        raise SourceError('UNAPPROVED_SOURCE')
    client = client or httpx.Client(timeout=15, follow_redirects=False)
    deadline = time.monotonic() + 55
    try:
        for attempt in range(3):
            if owned and url.startswith(('https://api.open-meteo.com/', 'https://archive-api.open-meteo.com/')):
                reserve_weather_attempt()
            try:
                with client.stream('GET', url, params=params, follow_redirects=False) as response:
                    if response.status_code in (401, 403):
                        raise SourceError('AUTHENTICATION_FAILED')
                    if response.status_code == 429 or response.status_code >= 500:
                        if attempt == 2:
                            raise SourceError('RATE_LIMITED' if response.status_code == 429 else 'PROVIDER_UNAVAILABLE')
                        try:
                            delay = min(10, max(0, float(response.headers.get('Retry-After', 2**attempt))))
                        except ValueError:
                            delay = 2**attempt
                    elif response.status_code != 200:
                        raise SourceError('PROVIDER_REQUEST_FAILED')
                    else:
                        raw = bytearray()
                        for chunk in response.iter_bytes(chunk_size=65536):
                            if time.monotonic() >= deadline:
                                raise SourceError('CONNECTION_FAILED')
                            if len(raw) + len(chunk) > MAX_RESPONSE:
                                raise SourceError('INVALID_RESPONSE')
                            raw.extend(chunk)
                        try:
                            data = json.loads(raw)
                            if not isinstance(data, dict):
                                raise ValueError()
                            return data
                        except (ValueError, RecursionError):
                            raise SourceError('INVALID_RESPONSE') from None
            except httpx.TransportError:
                if attempt == 2:
                    raise SourceError('CONNECTION_FAILED') from None
                delay = 2**attempt
            if time.monotonic() + delay >= deadline:
                raise SourceError('CONNECTION_FAILED')
            sleep(delay)
    finally:
        if owned:
            client.close()
