"""Ephemeral single-process sessions. Knowing the UUID alone cannot resume a session."""

from collections import deque
from contextlib import contextmanager
from dataclasses import dataclass, field
from secrets import compare_digest, token_urlsafe
from threading import Lock
from time import monotonic
from uuid import UUID, uuid4

from fastapi import HTTPException


@dataclass
class Session:
    id: UUID = field(default_factory=uuid4)
    token: str = field(default_factory=lambda: token_urlsafe(32), repr=False)
    touched: float = field(default_factory=monotonic)
    busy: bool = False
    slots: dict = field(default_factory=dict)
    history: deque = field(default_factory=lambda: deque(maxlen=6))
    pending: str | None = None


class Sessions:
    def __init__(self, ttl=1200, capacity=256):
        self.ttl, self.capacity = ttl, capacity
        self.items = {}
        self.lock = Lock()

    @contextmanager
    def turn(self, request):
        with self.lock:
            now = monotonic()
            for key in [
                k
                for k, v in self.items.items()
                if not v.busy and now - v.touched > self.ttl
            ]:
                del self.items[key]
            session = self.items.get(request.conversation_id)
            if request.conversation_id is not None:
                token = (
                    request.session_token.get_secret_value()
                    if request.session_token
                    else ""
                )
                if not session or not compare_digest(
                    session.token.encode(), token.encode()
                ):
                    raise HTTPException(
                        404,
                        "Conversation expired or unavailable. Start a new conversation.",
                    )
                if session.busy:
                    raise HTTPException(409, "A turn is already in progress.")
                if request.reset:
                    del self.items[session.id]
                    session = None
            elif request.session_token:
                raise HTTPException(404, "Conversation unavailable.")
            if session is None:
                if len(self.items) >= self.capacity:
                    raise HTTPException(
                        429, "Conversation capacity reached. Retry later."
                    )
                session = Session()
                self.items[session.id] = session
            session.busy = True
        try:
            yield session
        finally:
            with self.lock:
                session.touched = monotonic()
                session.busy = False


sessions = Sessions()
