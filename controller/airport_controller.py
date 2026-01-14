"""
Controlador de navegación de aeropuertos.

Endpoint:
  GET /navigation/airports?limit=X&offset=Y

Requisitos:
  - AuthMiddleware (token obligatorio si así lo configuraste).
  - AirportService para consumo y persistencia.

Retorna estructura de aviationstack + campo local_storage con estadística de inserts.
"""

from fastapi import APIRouter, Query, Depends

from middleware.rate_limit_dependency import rate_limit_post_airport
from models.airport import AirportCreate, AirportUpdate
from services.airport_crud_service import get_airport_by_id, create_airport, replace_airport, update_airport, \
    delete_airport
from services.airport_service import AirportService

router = APIRouter(prefix="/navigation", tags=["Navigation"])

@router.get("/airports", summary="Lista paginada de aeropuertos (consumo y persistencia)")
async def list_airports(
    limit: int = Query(10, description="Número de aeropuertos por página (1-10000)", ge=1, le=10000),
    offset: int = Query(0, description="Desplazamiento inicial (>=0)", ge=0),
):
    payload = await AirportService.fetch_and_store_airports(limit=limit, offset=offset)
    return {
        "success": True,
        "message": "Aeropuertos obtenidos correctamente",
        "data": payload
    }

@router.get("/airports/{airport_id}", summary="Obtener aeropuerto por id")
async def get_airport(airport_id: str):
    doc = await get_airport_by_id(airport_id)
    return {"success": True, "data": doc}

@router.post(
    "/airports",
    summary="Crear nuevo aeropuerto",
    dependencies=[Depends(rate_limit_post_airport)]
)
async def post_airport(payload: AirportCreate):
    doc = await create_airport(payload)
    return {"success": True, "message": "Aeropuerto creado", "data": doc}

@router.put("/airports/{airport_id}", summary="Reemplazar aeropuerto (PUT)")
async def put_airport(airport_id: str, payload: AirportCreate):
    doc = await replace_airport(airport_id, payload)
    return {"success": True, "message": "Aeropuerto reemplazado", "data": doc}

@router.patch("/airports/{airport_id}", summary="Actualizar parcial aeropuerto (PATCH)")
async def patch_airport(airport_id: str, payload: AirportUpdate):
    doc = await update_airport(airport_id, payload)
    return {"success": True, "message": "Aeropuerto actualizado", "data": doc}

@router.delete("/airports/{airport_id}", summary="Eliminar aeropuerto")
async def delete_airport_endpoint(airport_id: str):
    result = await delete_airport(airport_id)
    return {"success": True, "message": "Aeropuerto eliminado", "data": result}

