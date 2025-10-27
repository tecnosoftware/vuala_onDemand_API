# FastAPI Backend API - Proyecto VUALA

API REST profesional desarrollada con FastAPI, Python 3.12 y PostgreSQL 17.6, siguiendo las mejores prácticas de desarrollo y patrones de diseño.

## 🏗️ Arquitectura

El proyecto está estructurado en capas bien definidas:

- **Rutas (Routes)**: Definición de endpoints de la API
- **Controladores (Controllers)**: Manejo de peticiones HTTP y respuestas
- **Servicios (Services)**: Lógica de negocio
- **Modelos (Models)**: Definición de entidades de base de datos
- **Schemas**: Validación de datos con Pydantic

## 🎯 Patrones de Diseño Implementados

### Singleton
- Implementado en `app/core/database.py`
- Garantiza una única instancia de la conexión a la base de datos
- Optimiza el uso de recursos y conexiones

### Factory
- Implementado en `app/core/db_factory.py`
- Crea diferentes tipos de repositorios según sea necesario
- Facilita la extensibilidad y mantenimiento del código

## 🚀 Tecnologías

- **Python 3.12**: Lenguaje de programación
- **FastAPI**: Framework web moderno y de alto rendimiento
- **PostgreSQL 17.6**: Base de datos relacional
- **SQLAlchemy**: ORM para Python
- **Alembic**: Herramienta de migraciones de base de datos
- **Pydantic**: Validación de datos y configuración
- **Docker & Docker Compose**: Containerización

## 📁 Estructura del Proyecto

```
vuala-backend-api/
├── app/
│   ├── __init__.py
│   ├── main.py                 # Punto de entrada de la aplicación
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py         # Configuración de la aplicación
│   ├── core/
│   │   ├── __init__.py
│   │   ├── database.py         # Singleton de conexión a BD
│   │   └── db_factory.py       # Factory de repositorios
│   ├── models/
│   │   ├── __init__.py
│   │   └── user.py             # Modelo de usuario
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── user.py             # Schemas de validación
│   ├── services/
│   │   ├── __init__.py
│   │   └── user_service.py     # Lógica de negocio
│   ├── controllers/
│   │   ├── __init__.py
│   │   └── user_controller.py  # Controlador de usuarios
│   └── routes/
│       ├── __init__.py
│       ├── user_routes.py      # Rutas de usuarios
│       └── health_routes.py    # Rutas de health check
├── alembic/
│   ├── env.py                  # Configuración de Alembic
│   ├── script.py.mako          # Template de migraciones
│   └── versions/               # Migraciones de base de datos
├── .env.example                # Variables de entorno ejemplo
├── .gitignore
├── alembic.ini                 # Configuración de Alembic
├── docker-compose.yml          # Orquestación de servicios
├── Dockerfile                  # Imagen de Docker
├── requirements.txt            # Dependencias de Python
└── README.md                   # Este archivo
```

## 🛠️ Instalación y Configuración

### Prerequisitos

- Docker y Docker Compose instalados
- Git

### Pasos de Instalación

1. **Clonar el repositorio**
```bash
git clone <repository-url>
cd vuala-backend-api
```

2. **Crear archivo de variables de entorno**
```bash
cp .env.example .env
```

3. **Editar el archivo .env** (opcional)
Ajusta las variables según tus necesidades.

4. **Construir y ejecutar los contenedores**
```bash
docker-compose up --build
```

La API estará disponible en:
- API: http://localhost:8000
- Documentación Swagger: http://localhost:8000/docs
- Documentación ReDoc: http://localhost:8000/redoc
- pgAdmin: http://localhost:5050

## 📝 Variables de Entorno

Las principales variables de entorno son:

```env
# Application
APP_NAME=FastAPI Application
APP_VERSION=1.0.0
DEBUG=True

# Database
DB_HOST=postgres
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=postgres
DB_NAME=vuala_db

# Security
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

## 🔄 Migraciones de Base de Datos

### Crear una nueva migración

```bash
# Dentro del contenedor
docker-compose exec api alembic revision --autogenerate -m "descripción"
```

### Aplicar migraciones

```bash
docker-compose exec api alembic upgrade head
```

### Revertir migración

```bash
docker-compose exec api alembic downgrade -1
```

## 📚 Uso de la API

### Endpoints Principales

#### Health Check
```bash
GET /health
GET /health/db
```

#### Usuarios

**Crear usuario**
```bash
POST /api/v1/users/
Content-Type: application/json

{
  "email": "user@example.com",
  "username": "username",
  "full_name": "John Doe",
  "password": "securepassword123"
}
```

**Obtener usuario**
```bash
GET /api/v1/users/{user_id}
```

**Listar usuarios**
```bash
GET /api/v1/users/?skip=0&limit=100
```

**Actualizar usuario**
```bash
PUT /api/v1/users/{user_id}
Content-Type: application/json

{
  "full_name": "Jane Doe"
}
```

**Eliminar usuario**
```bash
DELETE /api/v1/users/{user_id}
```

## 🧪 Testing

Para ejecutar tests (cuando estén implementados):

```bash
docker-compose exec api pytest
```

## 🐳 Comandos Docker Útiles

```bash
# Ver logs
docker-compose logs -f api

# Reiniciar servicios
docker-compose restart

# Detener servicios
docker-compose down

# Detener y eliminar volúmenes
docker-compose down -v

# Ejecutar comandos dentro del contenedor
docker-compose exec api bash
```

## 📊 Acceso a pgAdmin

1. Abrir http://localhost:5050
2. Credenciales:
   - Email: admin@admin.com
   - Password: admin
3. Agregar servidor:
   - Host: postgres
   - Port: 5432
   - Database: vuala_db
   - Username: postgres
   - Password: postgres

## 🔒 Seguridad

- Las contraseñas se hashean con bcrypt
- Tokens JWT para autenticación (preparado para implementar)
- Variables sensibles en archivos .env (no versionados)
- Usuario no-root en contenedor Docker

## 🚀 Despliegue en Producción

Antes de desplegar:

1. Cambiar `DEBUG=False` en .env
2. Usar contraseñas seguras
3. Configurar SECRET_KEY único
4. Configurar CORS apropiadamente
5. Usar PostgreSQL externo o con volúmenes persistentes
6. Configurar SSL/TLS
7. Implementar rate limiting
8. Configurar logs y monitoreo

## 🤝 Contribución

1. Fork el proyecto
2. Crear una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abrir un Pull Request

## 📄 Licencia

Este proyecto es privado y confidencial.

## 👥 Autores

- Tu Nombre - Desarrollo Inicial

## 📞 Contacto

Para preguntas o soporte, contactar a: tu-email@example.com
