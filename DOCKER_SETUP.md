# 🐳 Guía de Configuración con Docker

## 📋 Requisitos Previos

- ✅ Docker Desktop instalado y corriendo
- ✅ Base de datos PostgreSQL existente (local o remota)
- ✅ Git para clonar el repositorio

---

## 🚀 Configuración Inicial

### 1. Clonar el Repositorio

```bash
git clone <tu-repo-url>
cd vuala-backend-api
```

### 2. Configurar Variables de Entorno

#### Copiar el archivo de ejemplo:
```bash
cp .env.example .env
```

#### Editar `.env` con tus datos:

```bash
# Base de Datos (tu PostgreSQL existente)
DATABASE_URL=postgresql://usuario:contraseña@host:5432/nombre_db

# Ejemplo local:
# DATABASE_URL=postgresql://postgres:postgres@localhost:5432/vuala_db

# Ejemplo remoto (Neon, Supabase, etc.):
# DATABASE_URL=postgresql://user:pass@host.region.neon.tech:5432/dbname

# JWT Configuration
SECRET_KEY=<GENERAR_UNA_KEY_SEGURA>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS (ajustar según tu frontend)
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# Environment
ENVIRONMENT=development
```

### 3. Generar SECRET_KEY Segura

**Opción A - Python:**
```bash
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

**Opción B - PowerShell:**
```powershell
[Convert]::ToBase64String((1..64 | ForEach-Object { Get-Random -Maximum 256 }))
```

**Opción C - OpenSSL:**
```bash
openssl rand -base64 64
```

**Copiar el resultado** y pegarlo en `.env`:
```
SECRET_KEY=tu_key_generada_aqui_muy_larga_y_segura
```

---

## 🏗️ Construir y Ejecutar con Docker

### Opción 1: Usando Docker Compose (Recomendado)

#### Construir la imagen:
```bash
docker-compose build
```

#### Iniciar el contenedor:
```bash
docker-compose up
```

#### Iniciar en segundo plano (detached):
```bash
docker-compose up -d
```

#### Ver logs:
```bash
docker-compose logs -f api
```

#### Detener:
```bash
docker-compose down
```

---

## 🔥 Hot-Reload Automático (¡Sin reiniciar!)

### ✅ ¡Ya está configurado!

El proyecto está configurado para **recarga automática** cuando haces cambios en el código:

**¿Cómo funciona?**
1. Tu código local (`./app`) se monta como volumen en el contenedor
2. Uvicorn detecta automáticamente los cambios con `--reload`
3. El servidor se reinicia automáticamente en 1-2 segundos

**Workflow de desarrollo:**
```bash
# 1. Inicia el contenedor (solo una vez)
docker-compose up

# 2. Edita tu código en VSCode/tu editor
# Por ejemplo: app/routes/user_routes.py

# 3. Guarda el archivo (Ctrl+S)

# 4. ¡Listo! Los cambios se aplican automáticamente
# Verás en los logs:
# INFO:     Will watch for changes in these directories: ['/app/app']
# INFO:     Detected file change in '/app/app/routes/user_routes.py'
# INFO:     Reloading...
```

### 📝 Qué archivos se recargan automáticamente:

✅ **Se recargan automáticamente:**
- `app/**/*.py` - Todo código Python en app/
- `app/routes/*.py` - Rutas
- `app/controllers/*.py` - Controladores
- `app/services/*.py` - Servicios
- `app/schemas/*.py` - Schemas
- `app/models/*.py` - Modelos
- Cualquier archivo Python en `/app`

❌ **Requieren reinicio manual:**
- `requirements.txt` - Nuevas dependencias
- `.env` - Variables de entorno
- `alembic/versions/*.py` - Migraciones (ejecutar manualmente)
- `Dockerfile` - Configuración de Docker
- `docker-compose.yml` - Configuración de compose

### 🔄 Si instalas nuevas dependencias:

```bash
# 1. Agrega la dependencia a requirements.txt
echo "nueva-libreria==1.0.0" >> requirements.txt

# 2. Reconstruye la imagen
docker-compose down
docker-compose build --no-cache
docker-compose up

# O en un solo comando:
docker-compose up --build
```

### 🐛 Si el hot-reload no funciona:

**Problema:** Los cambios no se detectan

**Solución:**
```bash
# Opción 1: Reiniciar el contenedor
docker-compose restart api

# Opción 2: Reconstruir y reiniciar
docker-compose up --build

# Opción 3: Verificar que los volúmenes están montados
docker inspect vuala_api | grep Mounts -A 20
```

**Verificar que hot-reload está activo:**
```bash
# Ver logs en tiempo real
docker-compose logs -f api

# Deberías ver:
# INFO:     Will watch for changes in these directories: ['/app/app']
# INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
# INFO:     Started reloader process [1] using WatchFiles
```

---

### Opción 2: Usando Docker directamente

#### Construir la imagen:
```bash
docker build -t vuala-api:latest .
```

#### Ejecutar el contenedor:
```bash
docker run -d \
  --name vuala_api \
  -p 8000:8000 \
  --env-file .env \
  -v $(pwd)/app:/app/app \
  vuala-api:latest
```

#### Ver logs:
```bash
docker logs -f vuala_api
```

#### Detener:
```bash
docker stop vuala_api
docker rm vuala_api
```

---

## 🗄️ Ejecutar Migraciones de Base de Datos

### Dentro del contenedor:

```bash
# Entrar al contenedor
docker exec -it vuala_api bash

# Ejecutar migraciones
alembic upgrade head

# Salir
exit
```

### Desde el host (si tienes Python local):

```bash
# Asegúrate de tener las dependencias instaladas
pip install -r requirements.txt

# Ejecutar migraciones
alembic upgrade head
```

---

## 🧪 Verificar que Funciona

### 1. Health Check
```bash
curl http://localhost:8000/api/health
```

**Respuesta esperada:**
```json
{
  "status": "ok",
  "message": "API is running"
}
```

### 2. Swagger UI
Abre en tu navegador:
```
http://localhost:8000/docs
```

### 3. Probar Login
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@vuala.com",
    "password": "admin123456"
  }'
```

---

## 📊 Scripts Útiles

### Inicializar Base de Datos con Datos de Prueba

```bash
# Entrar al contenedor
docker exec -it vuala_api bash

# Ejecutar script de inicialización
python scripts/init_db.py

# O el script completo
python scripts/init_db_complete.py
```

---

## 🔧 Comandos Útiles

### Ver contenedores corriendo:
```bash
docker ps
```

### Ver todos los contenedores:
```bash
docker ps -a
```

### Reiniciar el contenedor:
```bash
docker-compose restart api
```

### Reconstruir desde cero:
```bash
docker-compose down
docker-compose build --no-cache
docker-compose up
```

### Ver uso de recursos:
```bash
docker stats vuala_api
```

### Entrar al contenedor (bash):
```bash
docker exec -it vuala_api bash
```

### Limpiar todo (¡CUIDADO!):
```bash
docker-compose down -v
docker system prune -a
```

---

## 🌐 Configuración de Base de Datos

### Base de Datos Local

Si tienes PostgreSQL instalado localmente:

```env
DATABASE_URL=postgresql://postgres:postgres@host.docker.internal:5432/vuala_db
```

**Nota:** Usa `host.docker.internal` en lugar de `localhost` para conectar desde Docker a tu máquina host.

### Base de Datos Remota (Neon, Supabase, Railway, etc.)

```env
DATABASE_URL=postgresql://user:password@ep-host-123456.region.neon.tech:5432/dbname?sslmode=require
```

---

## 🐛 Troubleshooting

### Error: "Cannot connect to database"

**Solución:**
1. Verifica que tu base de datos esté corriendo
2. Verifica la `DATABASE_URL` en `.env`
3. Si es local, usa `host.docker.internal` en lugar de `localhost`
4. Verifica que el puerto 5432 esté abierto

### Error: "Port 8000 already in use"

**Solución:**
```bash
# Detener cualquier proceso en el puerto 8000
# Windows PowerShell:
Get-Process -Id (Get-NetTCPConnection -LocalPort 8000).OwningProcess | Stop-Process

# Linux/Mac:
lsof -ti:8000 | xargs kill -9
```

### Error: "No module named 'app'"

**Solución:**
Reconstruye la imagen:
```bash
docker-compose build --no-cache
```

### Logs no aparecen

**Solución:**
```bash
docker-compose logs -f --tail=100 api
```

### Cambios en el código no se reflejan

**Solución:**
1. Verifica que el volumen esté montado correctamente
2. Reinicia el contenedor: `docker-compose restart api`
3. Si no funciona, reconstruye: `docker-compose up --build`

---

## 📝 Variables de Entorno Importantes

| Variable | Descripción | Ejemplo |
|----------|-------------|---------|
| `DATABASE_URL` | URL de conexión a PostgreSQL | `postgresql://user:pass@host:5432/db` |
| `SECRET_KEY` | Clave secreta para JWT (64+ chars) | `generada_con_secrets.token_urlsafe(64)` |
| `ALGORITHM` | Algoritmo de JWT | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Tiempo de expiración del token | `30` |
| `CORS_ORIGINS` | Orígenes permitidos para CORS | `http://localhost:3000` |
| `ENVIRONMENT` | Entorno de ejecución | `development` o `production` |

---

## 🚀 Despliegue a Producción

### Cambios necesarios para producción:

1. **SECRET_KEY:** Generar una nueva y segura
2. **ENVIRONMENT:** Cambiar a `production`
3. **DATABASE_URL:** Usar base de datos de producción
4. **CORS_ORIGINS:** Configurar con el dominio real del frontend
5. **ACCESS_TOKEN_EXPIRE_MINUTES:** Considerar aumentar a 60 o 120
6. **Quitar volúmenes de desarrollo** en `docker-compose.yml`

### Ejemplo `.env` para producción:

```env
DATABASE_URL=postgresql://user:pass@prod-host:5432/vuala_db?sslmode=require
SECRET_KEY=<NUEVA_KEY_MUY_SEGURA_64_CHARS_MINIMO>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
CORS_ORIGINS=https://tu-dominio.com,https://www.tu-dominio.com
ENVIRONMENT=production
```

---

## 📚 Recursos Adicionales

- **FastAPI Docs:** https://fastapi.tiangolo.com/
- **Docker Docs:** https://docs.docker.com/
- **PostgreSQL Docs:** https://www.postgresql.org/docs/
- **Alembic Docs:** https://alembic.sqlalchemy.org/

---

## ✅ Checklist de Configuración

- [ ] Docker Desktop instalado y corriendo
- [ ] Repositorio clonado
- [ ] Archivo `.env` creado y configurado
- [ ] `DATABASE_URL` apunta a base de datos válida
- [ ] `SECRET_KEY` generada (64+ caracteres)
- [ ] Imagen Docker construida (`docker-compose build`)
- [ ] Contenedor iniciado (`docker-compose up`)
- [ ] Migraciones ejecutadas (`alembic upgrade head`)
- [ ] Health check funciona (`/api/health`)
- [ ] Swagger UI accesible (`/docs`)
- [ ] Base de datos inicializada (`init_db.py`)

---

## 🎉 ¡Listo!

Tu API de VUALA debería estar corriendo en:

- **API:** http://localhost:8000
- **Docs:** http://localhost:8000/docs
- **Health:** http://localhost:8000/api/health

**Para conectar tu frontend:**
```typescript
const API_BASE_URL = 'http://localhost:8000/api';
```

---

**Última actualización:** Octubre 2025  
**Versión de la API:** 1.0.0
