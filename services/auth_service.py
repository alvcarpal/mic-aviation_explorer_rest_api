"""
Servicio de autenticación usando método config.jwt_expiration_timedelta()
y evitando llamadas incorrectas a atributos string.
"""

from datetime import datetime
import jwt
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError
from fastapi import HTTPException
from models.user import UserModel
from config import config


class AuthService:

    @staticmethod
    def generate_token(user: UserModel, user_id: str) -> str:
        """
        Genera JWT con expiración configurable (JWT_EXPIRES_IN).
        user_id es el ObjectId convertido a string.
        """
        expires_delta = config.config.jwt_expiration_timedelta()  # <- Método existente en config
        payload = {
            "userId": user_id,
            "email": user.email,
            "name": user.name,
            "exp": datetime.utcnow() + expires_delta,
            "iat": datetime.utcnow(),
        }
        token = jwt.encode(payload, config.config.jwt_secret, algorithm="HS256")
        return token if isinstance(token, str) else token.decode()

    @staticmethod
    def extract_token_from_header(auth_header: str | None) -> str | None:
        if not auth_header:
            return None
        parts = auth_header.split()
        if len(parts) == 2 and parts[0].lower() == "bearer":
            return parts[1]
        return None

    @staticmethod
    def verify_token(token: str) -> dict:
        try:
            return jwt.decode(token, config.config.jwt_secret, algorithms=["HS256"])
        except ExpiredSignatureError:
            raise HTTPException(
                status_code=401,
                detail={"success": False, "message": "Token expirado"},
            )
        except InvalidTokenError:
            raise HTTPException(
                status_code=401,
                detail={"success": False, "message": "Token inválido"},
            )
        except Exception:
            raise HTTPException(
                status_code=401,
                detail={"success": False, "message": "Token inválido"},
            )