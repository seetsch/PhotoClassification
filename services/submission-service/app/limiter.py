from slowapi import Limiter

from app.config import settings
from app.dependencies import rate_limit_key

limiter = Limiter(key_func=rate_limit_key, default_limits=[settings.safety_rate_limit])
