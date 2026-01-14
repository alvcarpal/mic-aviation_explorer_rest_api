"""
Configuración de base de datos y gestión de acceso para MongoDB asíncrono con Motor.

- Configura el cliente asíncrono de MongoDB utilizando `motor.motor_asyncio`.
- Expone la base de datos y colecciones a través de dependencias asíncronas.
- Proporciona utilidades para inicializar y cerrar la conexión.
- Incluye un generador de dependencias para obtener colecciones específicas.

La variable de entorno `MONGODB_URI` controla la ubicación y base de datos por defecto.
"""

import os
import sys
import logging
from typing import AsyncGenerator, Optional
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase, AsyncIOMotorCollection

logger = logging.getLogger("uvicorn")

MONGO_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/aviation_explorer_db")

_client: Optional[AsyncIOMotorClient] = None
_db: Optional[AsyncIOMotorDatabase] = None


async def connect_mongo() -> None:
    """
    Inicializa la conexión asíncrona a MongoDB usando Motor.
    Debe llamarse una vez al inicio de la aplicación.
    """
    global _client, _db
    if _client is not None and _db is not None:
        return

    try:
        _client = AsyncIOMotorClient(MONGO_URI)
        default_name = MONGO_URI.rsplit("/", 1)[-1] or "aviation_explorer_db"
        _db = _client[default_name]
        logger.info("✅ Conectado a MongoDB (Motor) en %s", MONGO_URI)
    except Exception as e:
        logger.error("❌ Error de conexión a MongoDB: %s", e)
        print(MONGO_URI)
        sys.exit(1)


async def disconnect_mongo() -> None:
    global _client, _db
    if _client:
        _client.close()
        _client = None
        _db = None
        logger.info("🔌 Desconectado de MongoDB")


def get_database() -> AsyncIOMotorDatabase:
    """
    Devuelve la base de datos asíncrona actual.

    Returns:
        AsyncIOMotorDatabase: Instancia de la base de datos.
    Raises:
        RuntimeError: Si la base de datos no está inicializada.
    """
    if _db is None:
        raise RuntimeError("Base de datos no inicializada. Llama a connect_mongo() primero.")
    return _db


def get_collection(name: str) -> AsyncIOMotorCollection:
    """
    Devuelve una colección por nombre desde la base de datos actual.

    Args:
        name (str): Nombre de la colección.

    Returns:
        AsyncIOMotorCollection: Instancia de la colección solicitada.
    Raises:
        RuntimeError: Si la base de datos no está inicializada.
    """
    return get_database()[name]


async def generate_async_collection(name: str) -> AsyncGenerator[AsyncIOMotorCollection, None]:
    """
    Dependencia asíncrona para obtener una colección de MongoDB por nombre.
    Útil para inyectar colecciones en controladores/rutas.

    Args:
        name (str): Nombre de la colección a obtener.

    Yields:
        AsyncIOMotorCollection: Colección asíncrona de MongoDB lista para operaciones.
    """
    await connect_mongo()
    collection = get_collection(name)
    yield collection
