"""
Registro de manejadores globales de excepciones para FastAPI.

Objetivos:
- Unificar formato de respuesta JSON en errores.
- Prevenir exposición de trazas internas en producción.
- Convertir errores genéricos a estructura {"success": False, ...}.

Incluye:
- HTTPException: respeta status y detalle (si el detalle ya incluye success).
- RequestValidationError: errores de validación (422) transformados.
- Exception: fallback general (500) con mensaje genérico (o detalle en dev).
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from config import config


def register_exception_handlers(app: FastAPI):
    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        if isinstance(exc.detail, dict) and "success" in exc.detail:
            payload = exc.detail
        else:
            payload = {
                "success": False,
                "message": exc.detail if isinstance(exc.detail, str) else "Error HTTP",
            }
        return JSONResponse(status_code=exc.status_code, content=payload)

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        errors = []
        for err in exc.errors():
            loc = ".".join(str(part) for part in err.get("loc", []))
            msg = err.get("msg")
            errors.append(f"{loc}: {msg}")
        return JSONResponse(
            status_code=422,
            content={
                "success": False,
                "message": "Errores de validación en la petición",
                "errors": errors,
            },
        )

    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception):
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": "Error interno del servidor",
                "error": str(exc) if config.config.is_development else None,
            },
        )