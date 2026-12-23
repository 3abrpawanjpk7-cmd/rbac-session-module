import os

SESSION_COOKIE_NAME = "sid"
IDLE_TTL_SECONDS = int(os.getenv("IDLE_TTL_SECONDS", "1800"))
ABS_TTL_SECONDS = int(os.getenv("ABS_TTL_SECONDS", "86400"))
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
