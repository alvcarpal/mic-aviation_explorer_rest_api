"""
Controlador de autenticación (registro y login) adaptado a UserModel SIN campo `id`.
Se usa el `_id` del documento Mongo para:
- Construir la respuesta pública.
- Generar el token (pasando el user_id explícito).

Asegúrate de que AuthService.generate_token acepte un parámetro user_id (string).
"""

from datetime import datetime
from fastapi import APIRouter, Request, Depends, status, HTTPException
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from validators.auth_validators import validate_register, validate_login
from models.user import UserModel
from services.auth_service import AuthService
from services.password_service import hash_password, verify_password
from databases.aviation_database import connect_mongo, get_collection

router = APIRouter(prefix="/auth", tags=["Auth"])


async def get_user_collection():
    await connect_mongo()
    return get_collection("user")


@router.post("/register", status_code=status.HTTP_201_CREATED, summary="Registrar nuevo usuario")
async def register_endpoint(
    request: Request,
    user_collection = Depends(get_user_collection),
):
    data = await validate_register(request)
    email = data["email"]
    password = data["password"]
    name = data["name"]

    existing = await user_collection.find_one({"email": email})
    if existing:
        raise HTTPException(
            status_code=409,
            detail={"success": False, "message": "Ya existe un usuario con este email"},
        )

    hashed = hash_password(password)
    now = datetime.utcnow()
    doc = {
        "email": email,
        "password": hashed,
        "name": name,
        "createdAt": now,
        "updatedAt": now,
    }
    result = await user_collection.insert_one(doc)
    doc["_id"] = result.inserted_id

    user_model = UserModel.from_mongo(doc)
    user_id_str = str(doc["_id"])
    token = AuthService.generate_token(user_model, user_id=user_id_str)

    public_user = UserModel.doc_to_public(doc)

    return JSONResponse(
        status_code=201,
        content=jsonable_encoder({
            "success": True,
            "message": "Usuario registrado exitosamente",
            "data": {
                "user": public_user,
                "token": token,
                "expiresIn": "15d",
            }
        })
    )


@router.post("/login", status_code=status.HTTP_200_OK, summary="Autenticar usuario (login)")
async def login_endpoint(
    request: Request,
    user_collection = Depends(get_user_collection),
):
    data = await validate_login(request)
    name = data["name"]
    password = data["password"]

    doc = await user_collection.find_one({"name": name})
    if not doc:
        raise HTTPException(
            status_code=401,
            detail={"success": False, "message": "Credenciales inválidas"},
        )

    if not verify_password(password, doc["password"]):
        raise HTTPException(
            status_code=401,
            detail={"success": False, "message": "Credenciales inválidas"},
        )

    user_model = UserModel.from_mongo(doc)
    user_id_str = str(doc["_id"])
    token = AuthService.generate_token(user_model, user_id=user_id_str)

    public_user = UserModel.doc_to_public(doc)

    return JSONResponse(
        status_code=200,
        content=jsonable_encoder({
            "success": True,
            "message": "Login exitoso",
            "data": {
                "user": public_user,
                "token": token,
                "expiresIn": "15d",
            }
        })
    )