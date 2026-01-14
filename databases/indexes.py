"""
Script opcional para crear índices requeridos.
Ejecutar al inicio (importar en main o llamar manualmente).

Crea índice único sobre airport.id para prevenir duplicados.
"""

from databases.aviation_database import connect_mongo, get_collection

async def create_indexes():
    await connect_mongo()
    airport_col = get_collection("airport")
    await airport_col.create_index("id", unique=True, name="uniq_airport_id")