import json
import logging
import threading
from collections import OrderedDict
from time import monotonic
from uuid import uuid4

from starlette.responses import JSONResponse

from .config import MAX_BODY_BYTES

LOGGER = logging.getLogger("uvicorn.error")
WRITES = {"POST", "PATCH", "PUT", "DELETE"}


class LoginQuota:
    def __init__(self) -> None:
        self.attempts: OrderedDict[str, tuple[int, float]] = OrderedDict()
        self.lock = threading.Lock()

    def blocked(self, address: str) -> bool:
        with self.lock:
            now = monotonic()
            count, expires = self.attempts.get(address, (0, now + 60))
            if expires <= now:
                count, expires = 0, now + 60
            if count >= 12:
                return True
            if address not in self.attempts and len(self.attempts) >= 4096:
                self.attempts.popitem(last=False)
            self.attempts[address] = count + 1, expires
            self.attempts.move_to_end(address)
            return False


class HttpBoundary:
    def __init__(self, app) -> None:
        self.app = app
        self.quota = LoginQuota()

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request_id = uuid4().hex.encode()
        headers = dict(scope["headers"])

        async def send_with_headers(message) -> None:
            if message["type"] == "http.response.start":
                message["headers"] = [
                    *message["headers"],
                    (b"x-request-id", request_id),
                    (b"x-content-type-options", b"nosniff"),
                    (b"cache-control", b"no-store"),
                    (b"x-frame-options", b"DENY"),
                ]
                LOGGER.info(
                    json.dumps(
                        {
                            "event": "http_response",
                            "request_id": request_id.decode(),
                            "method": scope["method"],
                            "status": message["status"],
                        }
                    )
                )
            await send(message)

        async def reject(status: int, detail: str, extra=None) -> None:
            response = JSONResponse({"detail": detail}, status_code=status, headers=extra)
            await response(scope, receive, send_with_headers)

        if scope["method"] not in WRITES:
            await self.app(scope, receive, send_with_headers)
            return
        if headers.get(b"x-littrust-request") != b"1":
            await reject(403, "En-tête applicatif requis.")
            return

        if scope["path"] in {"/api/v1/auth/login", "/api/v1/auth/register"}:
            client = scope.get("client")
            if self.quota.blocked(client[0] if client else "local"):
                await reject(
                    429, "Trop de tentatives. Réessayez dans une minute.", {"Retry-After": "60"}
                )
                return

        body = bytearray()
        path = scope["path"]
        is_import = path == "/api/v1/datasets/import" or (
            path.startswith("/api/v1/lab/studies/") and path.endswith("/corpus")
        )
        limit = MAX_BODY_BYTES if is_import else 8192
        while True:
            event = await receive()
            if event["type"] == "http.disconnect":
                return
            if len(body) + len(event.get("body", b"")) > limit:
                await reject(413, "Requête trop volumineuse.")
                return
            body.extend(event.get("body", b""))
            if not event.get("more_body", False):
                break

        pending = True

        async def replay():
            nonlocal pending
            if pending:
                pending = False
                return {"type": "http.request", "body": bytes(body), "more_body": False}
            return await receive()

        await self.app(scope, replay, send_with_headers)
