"""
Servicio de aeropuertos:
- Consume la API externa aviationstack.
- Persiste nuevos aeropuertos en Mongo (colección 'airport').
- Devuelve la respuesta paginada original.

Requiere:
  - config.aviation_secret_key
  - Colección 'airport'
"""
from datetime import datetime
from typing import Dict, Any
import httpx
from fastapi import HTTPException
from models.airport import AirportModel
from config import config
from databases.aviation_database import connect_mongo, get_collection, logger


class AirportService:

    @staticmethod
    async def fetch_and_store_airports(limit: int, offset: int) -> Dict[str, Any]:
        if limit <= 0 or limit > 10000:
            raise HTTPException(
                status_code=400,
                detail={"success": False, "message": "Limit debe estar entre 1 y 100"}
            )
        if offset < 0:
            raise HTTPException(
                status_code=400,
                detail={"success": False, "message": "Offset no puede ser negativo"}
            )

        params = {
            "access_key": config.config.aviation_secret_key,
            "limit": limit,
            "offset": offset,
        }

        base_url = config.config.aviation_base_url
        logger.info(f"Llamando aviationstack: {base_url} con params {params}")

        async with httpx.AsyncClient(timeout=15.0) as client:
            try:
                resp = await client.get(base_url, params=params)
            except httpx.RequestError as e:
                raise HTTPException(
                    status_code=502,
                    detail={"success": False, "message": f"Error de red hacia aviationstack: {e}"}
                )

        if resp.status_code != 200:
            raise HTTPException(
                status_code=resp.status_code,
                detail={
                    "success": False,
                    "message": f"Error al consumir aviationstack (status {resp.status_code})",
                    "upstream_body": resp.text,
                },
            )

        try:
            payload = resp.json()
        except Exception:
            raise HTTPException(
                status_code=502,
                detail={"success": False, "message": "Respuesta inválida de aviationstack (JSON parse error)"}
            )

        data = payload.get("data", [])
        if not isinstance(data, list):
            raise HTTPException(
                status_code=502,
                detail={"success": False, "message": "Formato inesperado en 'data' de aviationstack"}
            )

        await connect_mongo()
        col = get_collection("airport")

        new_inserted = 0
        for raw in data:
            try:
                airport = AirportModel(**raw)
            except Exception:
                continue

            existing = await col.find_one({"id": airport.id})
            if existing:
                continue

            doc = airport.dict()
            doc["fetchedAt"] = datetime.utcnow().isoformat()
            try:
                await col.insert_one(doc)
                new_inserted += 1
            except Exception:
                continue

        payload["local_storage"] = {"newInserted": new_inserted}

        return payload