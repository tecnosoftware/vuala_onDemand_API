# Base image con Python 3.12
FROM python:3.12-slim

# Metadata
LABEL maintainer="your-email@example.com"
LABEL description="FastAPI Application with PostgreSQL"

# Establecer variables de entorno
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Crear directorio de trabajo
WORKDIR /app

# Instalar dependencias del sistema necesarias para psycopg2
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copiar requirements y instalar dependencias de Python
COPY requirements.txt .
RUN pip install --upgrade pip && \
    pip install -r requirements.txt

# Copiar configuración de alembic (para migraciones)
COPY ./alembic.ini /app/alembic.ini

# En desarrollo, el código se monta como volumen (no se copia)
# En producción, descomentar las siguientes líneas:
# COPY ./app /app/app
# COPY ./alembic /app/alembic

# Crear directorios necesarios con permisos correctos
RUN mkdir -p /app/app /app/alembic

# Exponer el puerto
EXPOSE 8000

# Comando para ejecutar la aplicación con hot-reload
# --reload: Reinicia automáticamente cuando detecta cambios en el código
# --reload-dir: Directorios a vigilar para cambios
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload", "--reload-dir", "/app/app"]
