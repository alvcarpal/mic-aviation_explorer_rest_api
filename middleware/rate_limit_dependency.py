"""
Dependencia de limitación de tasa para FastAPI utilizando estrategias de Token Bucket y Leaky Bucket.
Proporciona una función de limitación de tasa específica para la ruta POST /navigation/air
"""

from typing import Literal
from fastapi import Request, HTTPException
from utils.rate_limiter import rate_limiter_registry

Strategy = Literal["token_bucket", "leaky_bucket"]

def _key_from_request(request: Request) -> str:
    """
    Clave por usuario (si está en request.state.user) o IP+path.
    Ajusta según tu modelo de usuario (id/userId).
    """
    try:
        user = getattr(request.state, "user", None)
        if user and hasattr(user, "id"):
            return f"user:{user.id}:{request.url.path}"
        if user and hasattr(user, "userId"):
            return f"user:{user.userId}:{request.url.path}"
    except Exception:
        pass
    client_ip = request.client.host if request.client else "unknown"
    return f"ip:{client_ip}:{request.url.path}"

async def rate_limit_post_airport(request: Request):
    """
    Leaky Bucket para POST /navigation/airports:
    - capacity=5 (ráfaga máxima)
    - leak_rate=1.0 req/seg (ritmo sostenido ~1/s)
    """
    key = _key_from_request(request)
    bucket = rate_limiter_registry.get_leaky_bucket(key, capacity=5, leak_rate=1.0)
    allowed = bucket.allow(units=1.0)
    if not allowed:
        raise HTTPException(
            status_code=429,
            detail={"success": False, "message": "Demasiadas solicitudes, intenta más tarde"}
        )