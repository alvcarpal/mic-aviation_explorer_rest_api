"""
Ruta de verificación de salud (health check).

Define un endpoint para comprobar que el servicio está funcionando correctamente.
Devuelve un JSON con la clave "status" igual a "ok".
"""

from fastapi import APIRouter

api_router = APIRouter()


@api_router.get("/health", tags=["Health"])
async def health_check():
    """
    Endpoint simple de verificación de salud.
    Retorna una respuesta JSON con una única clave "status" y el valor "ok".
    """
    return {"status": "ok"}