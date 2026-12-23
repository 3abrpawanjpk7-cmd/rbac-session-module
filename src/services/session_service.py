import hashlib
import json
import secrets
import time
from typing import Optional
import redis
from src.config.settings import ABS_TTL_SECONDS, IDLE_TTL_SECONDS


class SessionService:
    def __init__(self, client: redis.Redis):
        self.r = client

    @staticmethod
    def _hash(token: str) -> str:
        return hashlib.sha256(token.encode("utf-8")).hexdigest()

    def create(self, user_id: str, roles: list[str]) -> str:
        raw = secrets.token_urlsafe(32)
        now = int(time.time())
        payload = {
            "uid": user_id,
            "roles": roles,
            "created": now,
            "last_seen": now,
        }
        self.r.setex(f"sess:{self._hash(raw)}", IDLE_TTL_SECONDS, json.dumps(payload))
        return raw

    def validate_and_touch(self, raw: Optional[str]) -> Optional[dict]:
        if not raw:
            return None
        key = f"sess:{self._hash(raw)}"
        data = self.r.get(key)
        if not data:
            return None
        payload = json.loads(data)
        now = int(time.time())
        if now - payload["created"] > ABS_TTL_SECONDS:
            self.r.delete(key)
            return None
        payload["last_seen"] = now
        self.r.setex(key, IDLE_TTL_SECONDS, json.dumps(payload))
        return payload

    def rotate(self, old_raw: str) -> Optional[str]:
        current = self.validate_and_touch(old_raw)
        if not current:
            return None
        self.revoke(old_raw)
        return self.create(current["uid"], current["roles"])

    def revoke(self, raw: Optional[str]) -> None:
        if raw:
            self.r.delete(f"sess:{self._hash(raw)}")

