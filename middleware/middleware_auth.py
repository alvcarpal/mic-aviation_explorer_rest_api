"""
Middleware para validar el contenido del token de la cabecera Authorization.

- Comprueba que el token venga presente en la cabecera.
- Verifica la validez del token usando AuthService.
- Si el token no es válido o no está presente, lanza una excepción HTTP 401.
- Si es válido, permite continuar con la petición.
"""

from typing import Optional
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from services.auth_service import AuthService
from databases.aviation_database import logger

PUBLIC_PATHS = {"/health", "/docs", "/redoc", "/openapi.json"}

class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.url.path in PUBLIC_PATHS:
            return await call_next(request)

        auth_header: Optional[str] = request.headers.get("Authorization")
        token = AuthService.extract_token_from_header(auth_header)

        if not token:
            raise HTTPException(
                status_code=401,
                detail={"success": False, "message": "Token requerido"}
            )

        AuthService.verify_token(token)
        logger.info("✅ Cabecera Authorization validada con éxito")
        return await call_next(request)
