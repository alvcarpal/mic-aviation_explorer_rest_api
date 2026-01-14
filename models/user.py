"""
Modelo Pydantic para usuarios SIN campo `id`.

Razón:
- MongoDB ya gestiona el identificador `_id` (ObjectId).
- Eliminamos el atributo `id` del modelo para simplificar y evitar errores de parseo.
- El modelo representa sólo los datos propios del usuario (email, password hash, etc.).

Notas importantes:
- Cuando necesites devolver el usuario en una respuesta JSON, añade el campo `id` (string) manualmente usando el `_id` del documento Mongo.
- `password` aquí debe almacenar el HASH (no la contraseña en texto plano).
- Si lees directamente documentos de Mongo, usa `UserModel.from_mongo(doc)` para construir el modelo (ignora `_id`).
- Usa `UserModel.doc_to_public(doc)` si quieres un dict listo para respuesta (incluye el `id` derivado de `_id` y omite `password`).

Funciones clave:
- from_mongo(doc): crea UserModel desde documento Mongo (sin id).
- to_mongo_dict(): genera dict para insertar/actualizar (sin `_id`).
- doc_to_public(doc): genera representación pública con `id` (str) sin contraseña.
"""

from datetime import datetime
from typing import Optional, Dict, Any, Union
from bson import ObjectId
from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic.alias_generators import to_camel


class MainModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        validate_assignment=True,
        arbitrary_types_allowed=True,
    )


class UserModel(MainModel):
    email: str
    password: str
    name: Optional[str] = None
    createdAt: datetime = Field(default_factory=datetime.utcnow)
    updatedAt: datetime = Field(default_factory=datetime.utcnow)

    def to_mongo_dict(self) -> Dict[str, Any]:
        """
        Dict listo para insertar/actualizar en MongoDB.
        NO incluye `_id` (Mongo lo genera en insert).
        """
        return {
            "email": self.email,
            "password": self.password,
            "name": self.name,
            "createdAt": self.createdAt,
            "updatedAt": self.updatedAt,
        }

    @classmethod
    def from_mongo(cls, doc: Dict[str, Any]) -> "UserModel":
        """
        Construye el modelo desde un documento Mongo.
        Ignora `_id` (se maneja fuera del modelo).
        """
        if not doc:
            raise ValueError("Documento vacío")
        return cls(
            email=doc.get("email", ""),
            password=doc.get("password", ""),
            name=doc.get("name"),
            createdAt=doc.get("createdAt") or datetime.utcnow(),
            updatedAt=doc.get("updatedAt") or datetime.utcnow(),
        )

    @staticmethod
    def doc_to_public(doc: Dict[str, Any]) -> Dict[str, Any]:
        """
        Representación pública segura del documento (incluye id, excluye password).
        Acepta documento crudo de Mongo (con `_id`).
        """
        _id = doc.get("_id")
        return {
            "id": str(_id) if isinstance(_id, ObjectId) else (_id if _id else None),
            "email": doc.get("email"),
            "name": doc.get("name"),
            "createdAt": doc.get("createdAt"),
            "updatedAt": doc.get("updatedAt"),
        }

    @staticmethod
    def mongo_id(id_or_str: Union[str, ObjectId]) -> ObjectId:
        """
        Convierte string/ObjectId a ObjectId (para filtros).
        """
        if isinstance(id_or_str, ObjectId):
            return id_or_str
        try:
            return ObjectId(id_or_str)
        except Exception as e:
            raise ValueError(f"ID inválido para ObjectId: {id_or_str}") from e