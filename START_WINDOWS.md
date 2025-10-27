# 🪟 Guía de Inicio para Windows

Instrucciones específicas para ejecutar el proyecto en Windows.

## ✅ Prerequisitos

1. **Docker Desktop para Windows**
   - Descargar de: https://www.docker.com/products/docker-desktop
   - Asegúrate de que está corriendo (ícono de ballena en la bandeja del sistema)

2. **PowerShell o CMD**
   - Viene preinstalado en Windows

## 🚀 Pasos para Iniciar

### 1. Crear el archivo .env

Abre PowerShell en la carpeta del proyecto y ejecuta:

```powershell
# Copiar el archivo de ejemplo
Copy-Item .env.example .env
```

O simplemente crea un archivo llamado `.env` con este contenido:

```env
APP_NAME=FastAPI Application
APP_VERSION=1.0.0
DEBUG=True
ENVIRONMENT=development

HOST=0.0.0.0
PORT=8000

DB_HOST=postgres
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=postgres
DB_NAME=vuala_db

SECRET_KEY=dev-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

CORS_ORIGINS=http://localhost:3000,http://localhost:8000
```

### 2. Iniciar los Servicios

En PowerShell o CMD:

```powershell
# Construir e iniciar todos los servicios
docker-compose up --build

# O en modo background
docker-compose up -d --build
```

**Espera unos segundos** mientras los contenedores se construyen e inician.

### 3. Verificar que Todo Funciona

Abre tu navegador y visita:

- **API**: http://localhost:8000
- **Documentación Swagger**: http://localhost:8000/docs
- **pgAdmin**: http://localhost:5050

### 4. Crear Datos de Prueba

En otra ventana de PowerShell:

```powershell
docker-compose exec api python scripts/init_db.py
```

## 📝 Comandos Útiles en Windows

### Ver Logs
```powershell
# Ver logs en tiempo real
docker-compose logs -f

# Ver logs solo de la API
docker-compose logs -f api
```

### Reiniciar Servicios
```powershell
docker-compose restart
```

### Detener Servicios
```powershell
# Detener (conserva datos)
docker-compose down

# Detener y eliminar todo
docker-compose down -v
```

### Acceder al Contenedor
```powershell
# Shell de la API (bash)
docker-compose exec api bash

# Si bash no funciona, usar sh
docker-compose exec api sh
```

### Migraciones
```powershell
# Crear migración
docker-compose exec api alembic revision --autogenerate -m "descripcion"

# Aplicar migraciones
docker-compose exec api alembic upgrade head
```

## 🧪 Probar la API con PowerShell

```powershell
# Health Check
Invoke-WebRequest -Uri "http://localhost:8000/health" | Select-Object -Expand Content

# Crear usuario
$body = @{
    email = "test@example.com"
    username = "testuser"
    full_name = "Test User"
    password = "testpassword123"
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:8000/api/v1/users/" `
    -Method POST `
    -ContentType "application/json" `
    -Body $body

# Listar usuarios
Invoke-WebRequest -Uri "http://localhost:8000/api/v1/users/" | Select-Object -Expand Content
```

## 🔧 Solución de Problemas en Windows

### Docker Desktop no está corriendo

1. Busca "Docker Desktop" en el menú de Windows
2. Inicia la aplicación
3. Espera a que el ícono de ballena en la bandeja del sistema esté estable

### Error: "drive has not been shared"

1. Abre Docker Desktop
2. Ve a Settings > Resources > File Sharing
3. Agrega la unidad donde está el proyecto (normalmente C:)
4. Haz clic en "Apply & Restart"

### Error: "port is already allocated"

Otro programa está usando el puerto 8000. Opciones:

**Opción 1**: Cambiar el puerto en `docker-compose.yml`:
```yaml
api:
  ports:
    - "8001:8000"  # Cambiar primer número
```

**Opción 2**: Encontrar y cerrar el programa que usa el puerto:
```powershell
# Ver qué está usando el puerto 8000
netstat -ano | findstr :8000

# Matar el proceso (reemplaza PID con el número mostrado)
taskkill /PID <PID> /F
```

### Los cambios en el código no se reflejan

Si los cambios no aparecen:

1. Asegúrate de que estás editando los archivos en la carpeta correcta
2. Verifica que el volumen esté montado en `docker-compose.yml`
3. Reinicia el contenedor:
   ```powershell
   docker-compose restart api
   ```

### Error de permisos al crear .env

Ejecuta PowerShell como Administrador:

1. Haz clic derecho en el ícono de PowerShell
2. Selecciona "Ejecutar como administrador"
3. Navega a la carpeta del proyecto
4. Intenta de nuevo

## 🎯 Recomendaciones para Windows

1. **Usa PowerShell en lugar de CMD** - PowerShell tiene mejores capacidades
2. **Instala Windows Terminal** - Proporciona una mejor experiencia de terminal
3. **Considera usar WSL2** - Windows Subsystem for Linux mejora el rendimiento de Docker

## 📱 Endpoints para Probar

Una vez que la API esté corriendo, prueba estos endpoints en tu navegador:

- `http://localhost:8000` - Mensaje de bienvenida
- `http://localhost:8000/health` - Estado de la aplicación
- `http://localhost:8000/health/db` - Estado de la base de datos
- `http://localhost:8000/docs` - Documentación interactiva
- `http://localhost:8000/api/v1/users/` - Lista de usuarios

## 🎉 ¡Listo!

Tu proyecto FastAPI está corriendo en Windows. Para más información, consulta el [README.md](README.md) o [QUICKSTART.md](QUICKSTART.md).

## 💡 Consejos Adicionales

- Usa **Visual Studio Code** con las extensiones:
  - Python
  - Docker
  - REST Client
  - Thunder Client (para probar APIs)

- Si trabajas frecuentemente con Docker, considera:
  - Asignar más recursos a Docker Desktop (Settings > Resources)
  - Habilitar WSL 2 backend para mejor rendimiento
