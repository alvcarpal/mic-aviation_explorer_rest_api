"""
Servicio para gestionar hashing y verificación de contraseñas.

Usa bcrypt_sha256 (Passlib) para evitar el límite práctico de 72 bytes de bcrypt puro.
Si se desea mantener bcrypt puro, cambiar schemes=["bcrypt"] y controlar longitud antes.
"""

from fastapi import HTTPException
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt_sha256"], deprecated="auto")

def hash_password(password: str) -> str:
    try:
        return pwd_context.hash(password)
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail={
                "success": False,
                "message": "Contraseña inválida",
                "errors": [str(e)],
            },
        )

def verify_password(password: str, hashed: str) -> bool:
    try:
        return pwd_context.verify(password, hashed)
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail={
                "success": False,
                "message": "Contraseña inválida",
                "errors": [str(e)],
            },
        )