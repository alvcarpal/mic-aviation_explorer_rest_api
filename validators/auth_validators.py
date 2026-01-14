"""
Validadores para registro y login de usuarios.

Se añaden:
- Verificación de longitud máxima de contraseña en bytes (bcrypt limita a 72).
- Mensajes de error claros para formato de email, fuerza de contraseña y límite bcrypt.

Si la contraseña excede 72 bytes se devuelve 400 (no se intenta hashear).
"""

import re
from typing import Dict, Any
from fastapi import Request, HTTPException

BCRYPT_MAX_BYTES = 72

EMAIL_REGEX = r"^[^\s@]+@[^\s@]+\.[^\s@]+$"
PASSWORD_COMPLEXITY_REGEX = r"(?=.*[a-z])(?=.*[A-Z])(?=.*\d)"


async def validate_register(request: Request) -> Dict[str, Any]:
    """
    Valida el cuerpo de la petición para registro.

    Reglas:
    - email: requerido, formato válido.
    - password: requerida, mínimo 6 caracteres, <=72 bytes, debe incluir mayúscula, minúscula y número.
    - name: opcional (si se incluye debe ser texto no vacío tras trim).
    """
    body = await request.json()
    email = body.get("email")
    password = body.get("password")
    name = body.get("name")
    errors = []

    if not email:
        errors.append("El email es requerido")
    elif not re.match(EMAIL_REGEX, str(email)):
        errors.append("El formato del email no es válido")

    if not password:
        errors.append("La contraseña es requerida")
    else:
        if len(password) < 6:
            errors.append("La contraseña debe tener al menos 6 caracteres")
        if not re.search(PASSWORD_COMPLEXITY_REGEX, password):
            errors.append(
                "La contraseña debe contener al menos una mayúscula, una minúscula y un número"
            )

    if name is not None:
        if not isinstance(name, str) or not name.strip():
            errors.append("El nombre debe ser un texto válido")

    if errors:
        raise HTTPException(
            status_code=400,
            detail={
                "success": False,
                "message": "Datos de registro inválidos",
                "errors": errors,
            },
        )

    return {
        "email": str(email).lower().strip(),
        "password": password,
        "name": name.strip() if isinstance(name, str) and name else None,
    }


async def validate_login(request: Request) -> Dict[str, Any]:
    """
    Valida el cuerpo de la petición para login.

    Reglas:
    - name: requerido.
    - password: requerida, <=72 bytes.
    """
    body = await request.json()
    name = body.get("name")
    password = body.get("password")
    errors = []

    if not name:
        errors.append("El nombre es requerido")

    if not password:
        errors.append("La contraseña es requerida")
    else:
        if len(password.encode("utf-8")) > BCRYPT_MAX_BYTES:
            errors.append(
                f"La contraseña no puede exceder {BCRYPT_MAX_BYTES} bytes (límite bcrypt)"
            )

    if errors:
        raise HTTPException(
            status_code=400,
            detail={
                "success": False,
                "message": "Credenciales inválidas",
                "errors": errors,
            },
        )

    return {"name": str(name).strip(), "password": password}