# Documentación de Endpoints (API Aeropuertos)

Este documento describe los endpoints disponibles de la API relacionados con navegación y gestión de aeropuertos. La API está protegida mediante middleware de autenticación (JWT). Para acceder a los endpoints protegidos, debes enviar el header `Authorization: Bearer <token>` válido.

Importante:
- Las rutas de documentación (`/docs`, `/redoc`, `/openapi.json`) pueden estar excluidas del middleware según configuración.
- El prefijo del router de navegación es: `/navigation`.

![estructura_proyecto.png](img%2Festructura_proyecto.png)

## Convenciones

- Autenticación: `Authorization: Bearer <token>`
- Formato de respuesta estándar:
  ```json
  {
    "success": true,
    "message": "Texto descriptivo",
    "data": {}
  }
  ```
- Errores:
  - 400: Petición inválida (validación)
  - 401: No autenticado / token inválido
  - 404: Recurso no encontrado
  - 409: Conflicto (duplicados)
  - 5xx: Error interno o de upstream

---

## 1. Navegación (consumo de API externa y persistencia incremental)

![swagger.png](img%2Fswagger.png)

### GET /navigation/airports
Obtiene una lista paginada de aeropuertos desde el proveedor externo y, además, persiste en MongoDB aquellos aeropuertos que aún no existan (según `id`).

- Query params:
  - `limit` (int, 1–10000): cantidad de elementos por página.
  - `offset` (int, >=0): desplazamiento inicial.
- Autenticación: Requerida.
- Respuesta (ejemplo):
  ```json
  {
    "success": true,
    "message": "Aeropuertos obtenidos correctamente",
    "data": {
      "pagination": {
        "offset": 0,
        "limit": 5,
        "count": 5,
        "total": 6711
      },
      "data": [
        {
          "id": "5627431",
          "gmt": "-10",
          "airport_id": "1",
          "iata_code": "AAA",
          "city_iata_code": "AAA",
          "icao_code": "NTGA",
          "country_iso2": "PF",
          "geoname_id": "6947726",
          "latitude": "-17.05",
          "longitude": "-145.41667",
          "airport_name": "Anaa",
          "country_name": "French Polynesia",
          "phone_number": null,
          "timezone": "Pacific/Tahiti"
        }
      ],
      "local_storage": {
        "newInserted": 5
      }
    }
  }
  ```
- Posibles errores:
  - 400 si `limit` está fuera de rango o `offset` es negativo.
  - 502 si hay error de red o formato inválido desde el proveedor externo.

---

## 2. CRUD de Aeropuertos (colección local)

Operan sobre la colección local `airport` en MongoDB. La clave primaria lógica es el campo `id` (string) del aeropuerto (no confundir con `_id` de Mongo).

### 2.1. GET /navigation/airports/{airport_id}
Obtiene un aeropuerto almacenado localmente por su `id`.

- Path params:
  - `airport_id` (string): identificador del aeropuerto (campo `id`).
- Respuesta (ejemplo):
  ```json
  {
    "success": true,
    "data": {
      "_id": "66f0c9d0e3c7c2e1a1234567",
      "id": "5627431",
      "iata_code": "AAA",
      "airport_name": "Anaa",
      "country_name": "French Polynesia",
      "timezone": "Pacific/Tahiti",
      "createdAt": "2025-11-26T10:00:00.000000",
      "updatedAt": "2025-11-26T10:00:00.000000"
    }
  }
  ```
- Errores:
  - 404 si el aeropuerto no existe.

### 2.2. POST /navigation/airports
Crea un nuevo aeropuerto en la colección local.

- Body (todos los campos del modelo son aceptados; `id` es obligatorio):
  ```json
  {
    "id": "5627431",
    "gmt": "-10",
    "airport_id": "1",
    "iata_code": "AAA",
    "city_iata_code": "AAA",
    "icao_code": "NTGA",
    "country_iso2": "PF",
    "geoname_id": "6947726",
    "latitude": "-17.05",
    "longitude": "-145.41667",
    "airport_name": "Anaa",
    "country_name": "French Polynesia",
    "phone_number": null,
    "timezone": "Pacific/Tahiti"
  }
  ```
- Respuesta (ejemplo):
  ```json
  {
    "success": true,
    "message": "Aeropuerto creado",
    "data": {
      "_id": "66f0c9d0e3c7c2e1a1234567",
      "id": "5627431",
      "iata_code": "AAA",
      "airport_name": "Anaa",
      "country_name": "French Polynesia",
      "createdAt": "2025-11-26T10:05:00.000000",
      "updatedAt": "2025-11-26T10:05:00.000000"
    }
  }
  ```
- Errores:
  - 409 si ya existe un aeropuerto con el mismo `id`.

### 2.3. PUT /navigation/airports/{airport_id}
Reemplaza completamente un aeropuerto (upsert). Requiere un body completo tipo creación.

- Path params:
  - `airport_id` (string): identificador lógico del aeropuerto a reemplazar.
- Body: igual que POST (incluye `id`).
- Respuesta (ejemplo):
  ```json
  {
    "success": true,
    "message": "Aeropuerto reemplazado",
    "data": {
      "_id": "66f0c9d0e3c7c2e1a1234567",
      "id": "5627431",
      "iata_code": "AAA",
      "airport_name": "Anaa",
      "country_name": "French Polynesia",
      "updatedAt": "2025-11-26T10:10:00.000000"
    }
  }
  ```
- Errores:
  - 500 si falló el reemplazo por causas internas (poco frecuente).

### 2.4. PATCH /navigation/airports/{airport_id}
Actualiza parcialmente un aeropuerto (solo los campos presentes en el body).

- Path params:
  - `airport_id` (string)
- Body (ejemplo parcial):
  ```json
  {
    "airport_name": "Anaa Updated",
    "timezone": "Pacific/Tahiti"
  }
  ```
- Respuesta (ejemplo):
  ```json
  {
    "success": true,
    "message": "Aeropuerto actualizado",
    "data": {
      "_id": "66f0c9d0e3c7c2e1a1234567",
      "id": "5627431",
      "airport_name": "Anaa Updated",
      "timezone": "Pacific/Tahiti",
      "updatedAt": "2025-11-26T10:12:00.000000"
    }
  }
  ```
- Errores:
  - 400 si no se envían campos a actualizar.
  - 404 si el aeropuerto no existe.

### 2.5. DELETE /navigation/airports/{airport_id}
Elimina un aeropuerto de la colección local.

- Path params:
  - `airport_id` (string)
- Respuesta (ejemplo):
  ```json
  {
    "success": true,
    "message": "Aeropuerto eliminado",
    "data": {
      "deleted": true,
      "id": "5627431"
    }
  }
  ```
- Errores:
  - 404 si el aeropuerto no existe.

---

## Notas de seguridad y uso

- Todos los endpoints de navegación y CRUD pueden estar protegidos por el middleware de autenticación; envía un token válido en el header `Authorization`.
- Si el middleware excluye ciertas rutas (por ejemplo `/health`, `/docs`), esas rutas no requieren token.
- Los endpoints de CRUD trabajan únicamente con la colección local; el endpoint `/navigation/airports` es el que realiza llamadas al proveedor externo y persiste de forma incremental.

## Ejemplos curl

- GET listado paginado (externo + persistencia):
  ```bash
  curl -X GET "http://localhost:3000/navigation/airports?limit=5&offset=0" \
    -H "Authorization: Bearer TU_TOKEN"
  ```

- GET por id (local):
  ```bash
  curl -X GET "http://localhost:3000/navigation/airports/5627431" \
    -H "Authorization: Bearer TU_TOKEN"
  ```

- POST crear:
  ```bash
  curl -X POST "http://localhost:3000/navigation/airports" \
    -H "Authorization: Bearer TU_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{"id":"5627431","iata_code":"AAA","airport_name":"Anaa","country_name":"French Polynesia"}'
  ```

- PUT reemplazar:
  ```bash
  curl -X PUT "http://localhost:3000/navigation/airports/5627431" \
    -H "Authorization: Bearer TU_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{"id":"5627431","iata_code":"AAA","airport_name":"Anaa","country_name":"French Polynesia"}'
  ```

- PATCH actualizar parcial:
  ```bash
  curl -X PATCH "http://localhost:3000/navigation/airports/5627431" \
    -H "Authorization: Bearer TU_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{"airport_name":"Anaa Updated","timezone":"Pacific/Tahiti"}'
  ```

- DELETE:
  ```bash
  curl -X DELETE "http://localhost:3000/navigation/airports/5627431" \
    -H "Authorization: Bearer TU_TOKEN"
  ```
  
En Aviation API.postman_collection.json se incluyen ejemplos de peticiones para Postman.

---

## 3. Despliegue con Docker y Docker Compose

Esta sección explica cómo construir y levantar el servicio con Docker y docker-compose.

### 3.1. Dockerfile (API)

Ejemplo de Dockerfile para una API FastAPI con Python 3.12:

```dockerfile
# syntax=docker/dockerfile:1
FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Instalar dependencias del sistema si las necesitas (ej. gcc para libs, ca-certificates, etc.)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Copiar requirements e instalar
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copiar el código
COPY . /app

# Exponer puerto (ajusta al que uses)
EXPOSE 3000

# Comando por defecto (usar uvicorn para FastAPI)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "3000"]
```

Puntos clave:
- Usa una imagen slim para reducir tamaño.
- Instala dependencias del sistema solo si son necesarias.
- Uvicorn como comando de arranque.

### 3.2. docker-compose.yml

Ejemplo con servicios: api y mongodb. Define variables de entorno para configuración (sin exponer secretos en el repo).

```yaml
version: "3.9"

services:
  api:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: aviation_api
    restart: unless-stopped
    ports:
      - "3000:3000"
    environment:
      NODE_ENV: "development"
      PORT: "3000"
      MONGODB_URI: "mongodb://mongodb:27017/aviation_explorer_db"
      JWT_SECRET: "cambia_esto_en_produccion"
      JWT_EXPIRES_IN: "15d"
      AVIATION_BASE_URL: "https://api.aviationstack.com/v1/airports"
      AVIATION_SECRET_KEY: "cambia_esto_en_entorno"
    depends_on:
      - mongodb

  mongodb:
    image: mongo:6.0
    container_name: aviation_mongodb
    restart: unless-stopped
    ports:
      - "27017:27017"
    volumes:
      - mongo_data:/data/db

volumes:
  mongo_data:
```

Puntos clave:
- `MONGODB_URI` apunta al servicio `mongodb` del compose.
- Se definen `AVIATION_BASE_URL` y `AVIATION_SECRET_KEY` como variables de entorno del contenedor `api`.

### 3.3. Levantar el stack

- Construir e iniciar:
  ```bash
  docker compose up -d --build
  ```
- Ver logs:
  ```bash
  docker compose logs -f api
  ```
- Reiniciar solo la API:
  ```bash
  docker compose restart api
  ```
- Parar y eliminar:
  ```bash
  docker compose down
  ```
- Limpieza de volúmenes (cuidado, borra datos de Mongo):
  ```bash
  docker compose down -v
  ```

### 3.4. Archivo .env (opcional recomendado)

Usa un archivo `.env` para inyectar variables sin hardcodearlas en el compose:

```
NODE_ENV=development
PORT=3000
MONGODB_URI=mongodb://mongodb:27017/aviation_explorer_db
JWT_SECRET=cambia_esto_en_produccion
JWT_EXPIRES_IN=15d
AVIATION_BASE_URL=https://api.aviationstack.com/v1/airports
AVIATION_SECRET_KEY=cambia_esto_en_entorno
```

Y en `docker-compose.yml`:

```yaml
env_file:
  - .env
```

### 3.5. Healthcheck (opcional)

Se puede añadir un healthcheck al servicio API para verificar que el contenedor está listo:

```yaml
healthcheck:
  test: ["CMD", "curl", "-f", "http://localhost:3000/health"]
  interval: 10s
  timeout: 3s
  retries: 5
```

---

## 4. Swagger (UI) y documentación

- Swagger UI: `/docs`
- ReDoc: `/redoc`
- JSON OpenAPI: `/openapi.json`

Las rutas son excluidas en el middleware para no requerir autenticación.

---