"""
Modelo Pydantic para aeropuertos tal como vienen de aviationstack.
El campo `id` (string) se usa como identificador único para almacenamiento local.
Se ignoran campos extra no definidos en el modelo.
"""

from typing import Optional
from pydantic import BaseModel, Field

class AirportModel(BaseModel):
    id: str = Field(..., description="Identificador único externo (string)")
    gmt: Optional[str] = None
    airport_id: Optional[str] = None
    iata_code: Optional[str] = None
    city_iata_code: Optional[str] = None
    icao_code: Optional[str] = None
    country_iso2: Optional[str] = None
    geoname_id: Optional[str] = None
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    airport_name: Optional[str] = None
    country_name: Optional[str] = None
    phone_number: Optional[str] = None
    timezone: Optional[str] = None

    class Config:
        extra = "ignore"

class AirportCreate(BaseModel):
    id: str
    gmt: Optional[str] = None
    airport_id: Optional[str] = None
    iata_code: Optional[str] = None
    city_iata_code: Optional[str] = None
    icao_code: Optional[str] = None
    country_iso2: Optional[str] = None
    geoname_id: Optional[str] = None
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    airport_name: Optional[str] = None
    country_name: Optional[str] = None
    phone_number: Optional[str] = None
    timezone: Optional[str] = None

class AirportUpdate(BaseModel):
    gmt: Optional[str] = None
    airport_id: Optional[str] = None
    iata_code: Optional[str] = None
    city_iata_code: Optional[str] = None
    icao_code: Optional[str] = None
    country_iso2: Optional[str] = None
    geoname_id: Optional[str] = None
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    airport_name: Optional[str] = None
    country_name: Optional[str] = None
    phone_number: Optional[str] = None