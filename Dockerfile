# Imagen base ligera con Python
FROM python:3.12-slim

# Variables para evitar creación de .pyc y forzar flush de stdout
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Instalar dependencias de sistema necesarias para bcrypt y openssl
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    openssl \
    wget \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Requirements (puedes crear un requirements.txt en el proyecto raíz)
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copiamos el código (si usas volumen, esto se sobreescribe en desarrollo)
COPY . /app

# Generar certificados autofirmados si no existen (dev only)
RUN mkdir -p /app/certs && \
    [ -f /app/certs/cert.pem ] || openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
      -subj "/C=ES/ST=Dev/L=Local/O=Dev/OU=Dev/CN=localhost" \
      -keyout /app/certs/key.pem -out /app/certs/cert.pem

EXPOSE 8443

# Comando por defecto (puede ser sobreescrito en docker-compose)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8443", "--ssl-keyfile", "certs/key.pem", "--ssl-certfile", "certs/cert.pem", "--proxy-headers"]