# 🚀 Guía de Inicio Rápido

Esta guía te ayudará a poner en marcha la aplicación en minutos.

## Prerequisitos

- Docker y Docker Compose instalados
- Git (opcional)

## Pasos para Iniciar

### 1. Configurar Variables de Entorno

Crea un archivo `.env` en la raíz del proyecto copiando el archivo de ejemplo:

```bash
cp .env.example .env
```

**Contenido recomendado para desarrollo:**

```env
# Application Settings
APP_NAME=FastAPI Application
APP_VERSION=1.0.0
DEBUG=True
ENVIRONMENT=development

# Server Configuration
HOST=0.0.0.0
PORT=8000

# Database Configuration
DB_HOST=postgres
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=postgres
DB_NAME=vuala_db

# Security
SECRET_KEY=dev-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS Origins
CORS_ORIGINS=http://localhost:3000,http://localhost:8000
```

### 2. Iniciar los Servicios con Docker

```bash
# Construir e iniciar todos los servicios
docker-compose up --build

# O ejecutar en modo detached (background)
docker-compose up -d --build
```

### 3. Verificar que Todo Funciona

Una vez que los servicios estén corriendo, abre tu navegador:

- **API Principal**: http://localhost:8000
- **Documentación Interactiva (Swagger)**: http://localhost:8000/docs
- **Documentación Alternativa (ReDoc)**: http://localhost:8000/redoc
- **pgAdmin**: http://localhost:5050

### 4. Crear Datos de Prueba (Opcional)

Puedes ejecutar el script de inicialización para crear usuarios de ejemplo:

```bash
docker-compose exec api python scripts/init_db.py
```

Esto creará:
- **Usuario Admin**: `admin` / `admin123456`
- **Usuario Demo**: `user` / `user123456`

### 5. Probar la API

#### Opción A: Usar Swagger UI
1. Ve a http://localhost:8000/docs
2. Expande el endpoint POST `/api/v1/users/`
3. Haz clic en "Try it out"
4. Usa este JSON de ejemplo:
```json
{
  "email": "nuevo@example.com",
  "username": "nuevousuario",
  "full_name": "Nuevo Usuario",
  "password": "password123"
}
```
5. Haz clic en "Execute"

#### Opción B: Usar cURL

```bash
# Health Check
curl http://localhost:8000/health

# Crear usuario
curl -X POST http://localhost:8000/api/v1/users/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "full_name": "Test User",
    "password": "testpassword123"
  }'

# Listar usuarios
curl http://localhost:8000/api/v1/users/

# Obtener usuario específico (reemplaza {user_id})
curl http://localhost:8000/api/v1/users/1
```

#### Opción C: Usar el Script de Prueba

En Linux/Mac:
```bash
bash scripts/test_api.sh
```

## 📊 Acceso a pgAdmin

Para administrar la base de datos visualmente:

1. Abre http://localhost:5050
2. Inicia sesión con:
   - Email: `admin@admin.com`
   - Contraseña: `admin`
3. Agrega un nuevo servidor:
   - Nombre: `Vuala Postgres`
   - Host: `postgres`
   - Port: `5432`
   - Database: `vuala_db`
   - Username: `postgres`
   - Password: `postgres`

## 🔄 Comandos Útiles

### Ver Logs

```bash
# Logs de todos los servicios
docker-compose logs -f

# Logs solo de la API
docker-compose logs -f api

# Logs solo de PostgreSQL
docker-compose logs -f postgres
```

### Reiniciar Servicios

```bash
# Reiniciar todos los servicios
docker-compose restart

# Reiniciar solo la API
docker-compose restart api
```

### Detener Servicios

```bash
# Detener servicios (conserva datos)
docker-compose down

# Detener y eliminar volúmenes (elimina datos)
docker-compose down -v
```

### Acceder al Contenedor

```bash
# Shell de la API
docker-compose exec api bash

# Shell de PostgreSQL
docker-compose exec postgres psql -U postgres -d vuala_db
```

### Migraciones de Base de Datos

```bash
# Crear una nueva migración automática
docker-compose exec api alembic revision --autogenerate -m "descripción"

# Aplicar migraciones pendientes
docker-compose exec api alembic upgrade head

# Ver historial de migraciones
docker-compose exec api alembic history

# Revertir última migración
docker-compose exec api alembic downgrade -1
```

## ⚡ Usando el Makefile (Linux/Mac)

Si estás en Linux o Mac, puedes usar el Makefile para comandos más cortos:

```bash
# Ver todos los comandos disponibles
make help

# Instalación completa
make install

# Modo desarrollo
make dev

# Ver logs
make logs

# Crear migración
make migration msg="mi nueva migración"

# Aplicar migraciones
make migrate

# Shell de la API
make shell

# Shell de base de datos
make db-shell
```

## 🐛 Solución de Problemas

### El puerto 8000 ya está en uso

Cambia el puerto en el archivo `.env` o en `docker-compose.yml`:

```yaml
ports:
  - "8001:8000"  # Cambiar 8000 por 8001
```

### Error de conexión a la base de datos

Asegúrate de que:
1. El contenedor de postgres esté corriendo: `docker-compose ps`
2. Las credenciales en `.env` sean correctas
3. Espera unos segundos después de iniciar los servicios

### Recrear todo desde cero

```bash
# Detener y eliminar todo
docker-compose down -v

# Eliminar imágenes
docker-compose rm -f

# Reconstruir y reiniciar
docker-compose up --build
```

## 📝 Próximos Pasos

1. Explora la documentación completa en el [README.md](README.md)
2. Revisa la estructura del código en `/app`
3. Personaliza los modelos según tus necesidades
4. Agrega autenticación JWT
5. Implementa tests unitarios
6. Configura CI/CD

## 🎉 ¡Listo!

Tu API FastAPI está funcionando. Comienza a construir tus endpoints siguiendo los ejemplos en `app/routes/user_routes.py`.

Para agregar nuevos recursos:
1. Crea el modelo en `app/models/`
2. Crea los schemas en `app/schemas/`
3. Crea el servicio en `app/services/`
4. Crea el controlador en `app/controllers/`
5. Crea las rutas en `app/routes/`
6. Registra el router en `app/main.py`
