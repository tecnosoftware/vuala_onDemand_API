# 📚 Guía Completa de Endpoints - API VUALA

Documentación completa de todos los endpoints de la API generados desde el schema de Prisma.

## 🗂️ Índice de Recursos

1. [Roles](#-roles)
2. [Usuarios](#-usuarios)
3. [Clientes](#-clientes)
4. [Riders](#-riders)
5. [Órdenes](#-órdenes)
6. [Vehículos](#-vehículos)
7. [Ubicaciones de Riders](#-ubicaciones-de-riders)
8. [Socios de Entrega](#-socios-de-entrega)

---

## 👑 Roles

**Base URL:** `/api/v1/roles`

### Endpoints

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/` | Crear nuevo rol |
| GET | `/{role_id}` | Obtener rol por ID |
| GET | `/` | Listar todos los roles |
| PUT | `/{role_id}` | Actualizar rol |
| DELETE | `/{role_id}` | Eliminar rol |

### Ejemplo de Creación

```json
POST /api/v1/roles/
{
  "name": "admin",
  "description": "Administrador del sistema"
}
```

---

## 👥 Usuarios

**Base URL:** `/api/v1/users`

### Endpoints

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/` | Crear nuevo usuario |
| GET | `/{user_id}` | Obtener usuario por ID |
| GET | `/` | Listar todos los usuarios |
| PUT | `/{user_id}` | Actualizar usuario |
| DELETE | `/{user_id}` | Eliminar usuario |

### Ejemplo de Creación

```json
POST /api/v1/users/
{
  "username": "johndoe",
  "name": "John Doe",
  "email": "john@example.com",
  "password": "securepassword123",
  "role_id": 1,
  "avatar": "https://example.com/avatar.jpg",
  "provider_id": null,
  "provider_name": null
}
```

---

## 🛍️ Clientes

**Base URL:** `/api/v1/customers`

### Endpoints

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/` | Crear nuevo cliente |
| GET | `/{customer_id}` | Obtener cliente por ID |
| GET | `/` | Listar todos los clientes |
| PUT | `/{customer_id}` | Actualizar cliente |
| DELETE | `/{customer_id}` | Eliminar cliente |

### Ejemplo de Creación

```json
POST /api/v1/customers/
{
  "name": "John",
  "lastname": "Doe",
  "address": "Av. Principal 123, Ciudad",
  "dni": "12345678",
  "date_of_birth": "1990-05-15",
  "user_id": 2
}
```

---

## 🏍️ Riders

**Base URL:** `/api/v1/riders`

### Endpoints

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/` | Crear nuevo rider |
| GET | `/{rider_id}` | Obtener rider por ID |
| GET | `/` | Listar todos los riders |
| GET | `/available/list` | Listar riders disponibles |
| PUT | `/{rider_id}` | Actualizar rider |
| PATCH | `/{rider_id}/status` | Actualizar estado del rider |
| DELETE | `/{rider_id}` | Eliminar rider |

### Estados de Rider

- `OFFLINE`: Desconectado
- `IDLE`: Disponible
- `ON_DELIVERY`: En entrega

### Ejemplo de Creación

```json
POST /api/v1/riders/
{
  "user_id": 4,
  "status": "IDLE",
  "phone": "+1234567890",
  "license_number": "LIC123456",
  "is_active": true
}
```

### Actualizar Estado

```json
PATCH /api/v1/riders/1/status
"IDLE"
```

---

## 📦 Órdenes

**Base URL:** `/api/v1/orders`

### Endpoints

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/` | Crear nueva orden |
| GET | `/{order_id}` | Obtener orden por ID |
| GET | `/` | Listar todas las órdenes |
| GET | `/customer/{customer_id}` | Órdenes de un cliente |
| GET | `/rider/{rider_id}` | Órdenes de un rider |
| GET | `/pending/list` | Órdenes pendientes |
| PATCH | `/{order_id}/assign-rider` | Asignar rider a orden |
| PATCH | `/{order_id}/status` | Actualizar estado |
| PUT | `/{order_id}` | Actualizar orden |
| DELETE | `/{order_id}` | Eliminar orden |

### Ejemplo de Creación

```json
POST /api/v1/orders/
{
  "customer_id": 1,
  "pickup_address": "Centro Comercial Plaza, Local 10",
  "delivery_address": "Av. Principal 123, Ciudad",
  "is_scheduled": false,
  "distance_km": 5.2,
  "estimated_time": "15 minutos",
  "estimated_price": 8.50
}
```

### Asignar Rider

```json
PATCH /api/v1/orders/1/assign-rider
{
  "rider_id": 1
}
```

### Actualizar Estado

```json
PATCH /api/v1/orders/1/status
{
  "status": "in_progress"
}
```

---

## 🚗 Vehículos

**Base URL:** `/api/v1/vehicles`

### Endpoints

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/` | Crear nuevo vehículo |
| GET | `/{vehicle_id}` | Obtener vehículo por ID |
| GET | `/rider/{rider_id}` | Obtener vehículo de un rider |
| GET | `/` | Listar todos los vehículos |
| PUT | `/{vehicle_id}` | Actualizar vehículo |
| DELETE | `/{vehicle_id}` | Eliminar vehículo |

### Tipos de Vehículo

- `MOTORCYCLE`: Motocicleta
- `CAR`: Automóvil
- `BICYCLE`: Bicicleta
- `SCOOTER`: Scooter

### Ejemplo de Creación

```json
POST /api/v1/vehicles/
{
  "rider_id": 1,
  "type": "MOTORCYCLE",
  "brand": "Honda",
  "model": "CBR 150",
  "year": 2022,
  "license_plate": "ABC-123",
  "color": "Rojo"
}
```

---

## 📍 Ubicaciones de Riders

**Base URL:** `/api/v1/rider-locations`

### Endpoints

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| PUT | `/last/{rider_id}` | Actualizar última ubicación |
| GET | `/last/{rider_id}` | Obtener última ubicación |
| POST | `/history` | Crear registro en historial |
| GET | `/history/{rider_id}` | Obtener historial de ubicaciones |
| GET | `/recent/{rider_id}` | Obtener ubicaciones recientes |

### Actualizar Última Ubicación

```json
PUT /api/v1/rider-locations/last/1
{
  "lat": -12.0464,
  "lng": -77.0428,
  "speed": 45.5,
  "heading": 180.0,
  "accuracy": 10.0,
  "battery": 85,
  "source": "android",
  "ts": "2024-01-27T10:30:00Z"
}
```

### Obtener Historial

```bash
GET /api/v1/rider-locations/history/1?skip=0&limit=100&start_date=2024-01-01T00:00:00Z
```

### Obtener Ubicaciones Recientes

```bash
GET /api/v1/rider-locations/recent/1?minutes=60
```

---

## 🤝 Socios de Entrega

**Base URL:** `/api/v1/delivery-partners`

### Endpoints

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/` | Crear nuevo socio |
| GET | `/{partner_id}` | Obtener socio por ID |
| GET | `/` | Listar todos los socios |
| GET | `/active/list` | Listar socios activos |
| PUT | `/{partner_id}` | Actualizar socio |
| DELETE | `/{partner_id}` | Eliminar socio |

### Ejemplo de Creación

```json
POST /api/v1/delivery-partners/
{
  "name": "Fast Delivery Inc",
  "email": "contact@fastdelivery.com",
  "phone": "+1555123456",
  "status": "active"
}
```

---

## 🔄 Flujos de Trabajo Comunes

### 1. Crear un Pedido Completo

```bash
# 1. Crear usuario
POST /api/v1/users/
{
  "username": "newcustomer",
  "name": "New Customer",
  "email": "new@customer.com",
  "password": "password123",
  "role_id": 2
}

# 2. Crear cliente
POST /api/v1/customers/
{
  "name": "New",
  "lastname": "Customer",
  "dni": "99999999",
  "user_id": <user_id_from_step_1>
}

# 3. Crear orden
POST /api/v1/orders/
{
  "customer_id": <customer_id_from_step_2>,
  "pickup_address": "Tienda XYZ",
  "delivery_address": "Casa del cliente",
  "estimated_price": 10.00
}

# 4. Asignar rider disponible
GET /api/v1/riders/available/list

PATCH /api/v1/orders/<order_id>/assign-rider
{
  "rider_id": <available_rider_id>
}

# 5. Actualizar estado
PATCH /api/v1/orders/<order_id>/status
{
  "status": "in_progress"
}
```

### 2. Registrar un Rider Nuevo

```bash
# 1. Crear usuario
POST /api/v1/users/
{
  "username": "newrider",
  "name": "New Rider",
  "email": "rider@example.com",
  "password": "rider123",
  "role_id": 3
}

# 2. Crear perfil de rider
POST /api/v1/riders/
{
  "user_id": <user_id_from_step_1>,
  "phone": "+1234567890",
  "license_number": "LIC789012",
  "status": "OFFLINE",
  "is_active": true
}

# 3. Registrar vehículo
POST /api/v1/vehicles/
{
  "rider_id": <rider_id_from_step_2>,
  "type": "MOTORCYCLE",
  "brand": "Yamaha",
  "model": "FZ-16",
  "year": 2023,
  "license_plate": "DEF-456",
  "color": "Negro"
}

# 4. Activar rider
PATCH /api/v1/riders/<rider_id>/status
"IDLE"
```

### 3. Rastrear Ubicación de Rider

```bash
# Actualizar ubicación en tiempo real
PUT /api/v1/rider-locations/last/<rider_id>
{
  "lat": -12.0500,
  "lng": -77.0450,
  "speed": 30.0,
  "heading": 90.0,
  "accuracy": 5.0,
  "battery": 70,
  "source": "ios",
  "ts": "2024-01-27T11:00:00Z"
}

# Obtener ubicación actual
GET /api/v1/rider-locations/last/<rider_id>

# Ver recorrido reciente
GET /api/v1/rider-locations/recent/<rider_id>?minutes=30
```

---

## 🔒 Códigos de Estado HTTP

| Código | Descripción |
|--------|-------------|
| 200 | OK - Solicitud exitosa |
| 201 | Created - Recurso creado |
| 400 | Bad Request - Datos inválidos |
| 404 | Not Found - Recurso no encontrado |
| 422 | Unprocessable Entity - Error de validación |
| 500 | Internal Server Error - Error del servidor |

---

## 📊 Paginación

Todos los endpoints de listado soportan paginación:

```bash
GET /api/v1/orders/?skip=0&limit=50
```

Parámetros:
- `skip`: Cantidad de registros a saltar (default: 0)
- `limit`: Límite de registros (default: 100, máximo: 1000)

---

## 🧪 Pruebas Rápidas

### Usando cURL

```bash
# Health check
curl http://localhost:8000/health

# Listar roles
curl http://localhost:8000/api/v1/roles/

# Crear un rol
curl -X POST http://localhost:8000/api/v1/roles/ \
  -H "Content-Type: application/json" \
  -d '{"name":"test","description":"Test Role"}'
```

### Usando la Documentación Interactiva

1. Abre http://localhost:8000/docs
2. Explora y prueba todos los endpoints
3. Todos los schemas están documentados automáticamente

---

## 📝 Notas Importantes

1. **Relaciones**: Los modelos tienen relaciones en cascada:
   - Al eliminar un usuario, se eliminan sus customers y riders
   - Al eliminar un customer, se eliminan sus órdenes
   - Al eliminar un rider, se elimina su vehículo y ubicaciones

2. **Validaciones**:
   - Emails y usernames deben ser únicos
   - DNI debe ser único por cliente
   - Un rider solo puede tener un vehículo
   - Las placas de vehículos deben ser únicas

3. **Estados**:
   - Las órdenes comienzan en estado "pending"
   - Los riders comienzan en estado "OFFLINE"
   - Los socios comienzan en estado "active"

4. **Seguridad**:
   - Las contraseñas se hashean automáticamente con bcrypt
   - No se retornan contraseñas en las respuestas

---

## 🚀 Próximas Características

- Autenticación JWT
- WebSockets para tracking en tiempo real
- Notificaciones push
- Sistema de calificaciones
- Reportes y estadísticas
- Integración con mapas
- Sistema de pagos

---

Para más detalles, consulta la [documentación interactiva](http://localhost:8000/docs).
