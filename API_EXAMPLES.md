# 📚 Ejemplos de Uso de la API

Colección completa de ejemplos para interactuar con la API.

## 🔍 Health Checks

### Verificar Estado de la API

```bash
GET /health
```

**Respuesta:**
```json
{
  "status": "healthy",
  "app_name": "FastAPI Application",
  "version": "1.0.0",
  "environment": "development"
}
```

### Verificar Conexión a Base de Datos

```bash
GET /health/db
```

**Respuesta:**
```json
{
  "status": "healthy",
  "database": "connected",
  "message": "Conexión a la base de datos exitosa"
}
```

## 👥 Gestión de Usuarios

### 1. Crear Usuario

```bash
POST /api/v1/users/
Content-Type: application/json
```

**Body:**
```json
{
  "email": "john.doe@example.com",
  "username": "johndoe",
  "full_name": "John Doe",
  "password": "securepassword123"
}
```

**Respuesta (201 Created):**
```json
{
  "id": 1,
  "email": "john.doe@example.com",
  "username": "johndoe",
  "full_name": "John Doe",
  "is_active": true,
  "created_at": "2024-01-27T10:30:00"
}
```

**cURL:**
```bash
curl -X POST "http://localhost:8000/api/v1/users/" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john.doe@example.com",
    "username": "johndoe",
    "full_name": "John Doe",
    "password": "securepassword123"
  }'
```

**PowerShell:**
```powershell
$body = @{
    email = "john.doe@example.com"
    username = "johndoe"
    full_name = "John Doe"
    password = "securepassword123"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/api/v1/users/" `
    -Method POST `
    -ContentType "application/json" `
    -Body $body
```

### 2. Obtener Usuario por ID

```bash
GET /api/v1/users/{user_id}
```

**Ejemplo:**
```bash
GET /api/v1/users/1
```

**Respuesta (200 OK):**
```json
{
  "id": 1,
  "email": "john.doe@example.com",
  "username": "johndoe",
  "full_name": "John Doe",
  "is_active": true,
  "created_at": "2024-01-27T10:30:00"
}
```

**cURL:**
```bash
curl -X GET "http://localhost:8000/api/v1/users/1"
```

**PowerShell:**
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/users/1"
```

### 3. Listar Todos los Usuarios

```bash
GET /api/v1/users/?skip=0&limit=100
```

**Parámetros de Query:**
- `skip`: Cantidad de registros a saltar (default: 0)
- `limit`: Límite de registros a retornar (default: 100, max: 1000)

**Respuesta (200 OK):**
```json
{
  "total": 2,
  "users": [
    {
      "id": 1,
      "email": "john.doe@example.com",
      "username": "johndoe",
      "full_name": "John Doe",
      "is_active": true,
      "created_at": "2024-01-27T10:30:00"
    },
    {
      "id": 2,
      "email": "jane.smith@example.com",
      "username": "janesmith",
      "full_name": "Jane Smith",
      "is_active": true,
      "created_at": "2024-01-27T11:45:00"
    }
  ]
}
```

**cURL:**
```bash
# Listar primeros 10 usuarios
curl -X GET "http://localhost:8000/api/v1/users/?skip=0&limit=10"

# Obtener siguientes 10 usuarios (paginación)
curl -X GET "http://localhost:8000/api/v1/users/?skip=10&limit=10"
```

**PowerShell:**
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/users/?skip=0&limit=10"
```

### 4. Actualizar Usuario

```bash
PUT /api/v1/users/{user_id}
Content-Type: application/json
```

**Body (todos los campos son opcionales):**
```json
{
  "email": "newemail@example.com",
  "username": "newusername",
  "full_name": "New Full Name",
  "password": "newsecurepassword",
  "is_active": true
}
```

**Ejemplo - Actualizar solo el nombre:**
```json
{
  "full_name": "John Michael Doe"
}
```

**Respuesta (200 OK):**
```json
{
  "id": 1,
  "email": "john.doe@example.com",
  "username": "johndoe",
  "full_name": "John Michael Doe",
  "is_active": true,
  "created_at": "2024-01-27T10:30:00"
}
```

**cURL:**
```bash
curl -X PUT "http://localhost:8000/api/v1/users/1" \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "John Michael Doe"
  }'
```

**PowerShell:**
```powershell
$body = @{
    full_name = "John Michael Doe"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/api/v1/users/1" `
    -Method PUT `
    -ContentType "application/json" `
    -Body $body
```

### 5. Eliminar Usuario

```bash
DELETE /api/v1/users/{user_id}
```

**Respuesta (200 OK):**
```json
{
  "message": "Usuario eliminado exitosamente",
  "user_id": 1
}
```

**cURL:**
```bash
curl -X DELETE "http://localhost:8000/api/v1/users/1"
```

**PowerShell:**
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/v1/users/1" -Method DELETE
```

## ❌ Manejo de Errores

### Usuario No Encontrado (404)

```json
{
  "detail": "Usuario no encontrado"
}
```

### Email o Username Duplicado (400)

```json
{
  "detail": "El email ya está registrado"
}
```

o

```json
{
  "detail": "El username ya está en uso"
}
```

### Error de Validación (422)

```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "value is not a valid email address",
      "type": "value_error.email"
    }
  ]
}
```

## 🔒 Validaciones

### Email
- Debe ser un email válido
- Único en el sistema

### Username
- Mínimo 3 caracteres
- Máximo 100 caracteres
- Único en el sistema

### Password
- Mínimo 8 caracteres
- Máximo 100 caracteres
- Se hashea automáticamente antes de almacenar

### Full Name
- Opcional
- Máximo 255 caracteres

## 🧪 Casos de Prueba Completos

### Flujo Completo: Crear, Obtener, Actualizar y Eliminar

```bash
# 1. Crear usuario
curl -X POST "http://localhost:8000/api/v1/users/" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "full_name": "Test User",
    "password": "testpassword123"
  }'
# Guardar el ID retornado (ej: 1)

# 2. Obtener el usuario creado
curl -X GET "http://localhost:8000/api/v1/users/1"

# 3. Actualizar el usuario
curl -X PUT "http://localhost:8000/api/v1/users/1" \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Test User Updated"
  }'

# 4. Listar todos los usuarios
curl -X GET "http://localhost:8000/api/v1/users/"

# 5. Eliminar el usuario
curl -X DELETE "http://localhost:8000/api/v1/users/1"

# 6. Verificar que fue eliminado (debe retornar 404)
curl -X GET "http://localhost:8000/api/v1/users/1"
```

## 📊 Usando Postman

1. Importa la colección usando esta estructura:
   - Base URL: `http://localhost:8000`
   - Endpoints como se muestran arriba

2. O descarga el cliente Thunder Client para VS Code

## 🎯 Tips de Uso

1. **Siempre verifica el health check** antes de comenzar a trabajar
2. **Usa la documentación interactiva** en `/docs` para probar endpoints
3. **Revisa los códigos de estado HTTP** para entender las respuestas
4. **Implementa paginación** cuando obtengas listas grandes
5. **Maneja errores apropiadamente** en tu cliente

## 🔐 Próximas Características (Para Implementar)

- Autenticación con JWT
- Refresh tokens
- Roles y permisos
- Búsqueda y filtrado de usuarios
- Rate limiting
- Webhooks

## 📖 Más Recursos

- [Documentación Swagger](http://localhost:8000/docs)
- [Documentación ReDoc](http://localhost:8000/redoc)
- [Guía de Inicio Rápido](QUICKSTART.md)
- [README Principal](README.md)
