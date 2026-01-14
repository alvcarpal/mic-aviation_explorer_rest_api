"""
Author: Alvaro Carmona Palomares
Fecha: 25 de noviembre de 2025
Versión: 1.0.0
Descripción:
    Modulo principal de la aplicación FastAPI que configura la API de autenticación y navegación de aeropuertos.
    Incluye:
    - Creación de índices en la base de datos al iniciar la aplicación.
    - Registro de manejadores de excepciones personalizados.
    - Middleware de autenticación.
    - Rutas para autenticación, navegación y verificación de salud.
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from databases.indexes import create_indexes
from errors.errors_handler import register_exception_handlers
from middleware.middleware_auth import AuthMiddleware
from controller.auth_controller import router as auth_router
from controller.health_controller import api_router as health_router
from controller.airport_controller import router as navigation_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        await create_indexes()
    except Exception as e:
        print(f"Error creando índices: {e}")
    yield

app = FastAPI(
    title="aviation-explorer-api",
    version="1.0.0",
    description="API de autenticación y navegación de aeropuertos"
)

register_exception_handlers(app)
app.add_middleware(AuthMiddleware)


app.include_router(auth_router)
app.include_router(navigation_router)
app.include_router(health_router)