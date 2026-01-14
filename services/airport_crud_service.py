"""
Servicio CRUD para la gestión de aeropuertos en la base de datos de aviación.
Proporciona funciones para crear, leer, actualizar y eliminar aeropuertos.
"""

from typing import Optional, Dict, Any
from fastapi import HTTPException
from datetime import datetime

from databases.aviation_database import connect_mongo, get_collection
from models.airport import AirportCreate, AirportUpdate

COLLECTION_NAME = "airport"

async def _get_collection():
    await connect_mongo()
    return get_collection(COLLECTION_NAME)

def _now_iso() -> str:
    return datetime.utcnow().isoformat()

async def get_airport_by_id(airport_id: str) -> Dict[str, Any]:
    col = await _get_collection()
    doc = await col.find_one({"id": airport_id})
    if not doc:
        raise HTTPException(status_code=404, detail={"success": False, "message": "Aeropuerto no encontrado"})
    if "_id" in doc:
        doc["_id"] = str(doc["_id"])
    return doc

async def create_airport(payload: AirportCreate) -> Dict[str, Any]:
    col = await _get_collection()
    existing = await col.find_one({"id": payload.id})
    if existing:
        raise HTTPException(status_code=409, detail={"success": False, "message": "Ya existe un aeropuerto con ese id"})

    doc = payload.dict()
    doc["createdAt"] = _now_iso()
    doc["updatedAt"] = doc["createdAt"]
    result = await col.insert_one(doc)
    doc["_id"] = str(result.inserted_id)
    return doc

async def replace_airport(airport_id: str, payload: AirportCreate) -> Dict[str, Any]:
    col = await _get_collection()
    doc = payload.dict()
    doc["updatedAt"] = _now_iso()
    existing = await col.find_one({"id": airport_id})
    if existing and existing.get("createdAt"):
        doc["createdAt"] = existing["createdAt"]
    else:
        doc["createdAt"] = doc["updatedAt"]

    result = await col.replace_one({"id": airport_id}, doc, upsert=True)
    final = await col.find_one({"id": airport_id})
    if final is None:
        raise HTTPException(status_code=500, detail={"success": False, "message": "Error al reemplazar aeropuerto"})
    final["_id"] = str(final["_id"])
    return final

async def update_airport(airport_id: str, payload: AirportUpdate) -> Dict[str, Any]:
    col = await _get_collection()
    updates = {k: v for k, v in payload.dict(exclude_unset=True).items()}
    if not updates:
        raise HTTPException(status_code=400, detail={"success": False, "message": "Sin cambios que aplicar"})
    updates["updatedAt"] = _now_iso()

    result = await col.update_one({"id": airport_id}, {"$set": updates})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail={"success": False, "message": "Aeropuerto no encontrado"})
    final = await col.find_one({"id": airport_id})
    final["_id"] = str(final["_id"])
    return final

async def delete_airport(airport_id: str) -> Dict[str, Any]:
    col = await _get_collection()
    result = await col.delete_one({"id": airport_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail={"success": False, "message": "Aeropuerto no encontrado"})
    return {"deleted": True, "id": airport_id}