# 🔐 Generar SECRET_KEY Segura

## ¿Qué es la SECRET_KEY?

La `SECRET_KEY` es una clave secreta utilizada para firmar los tokens JWT (JSON Web Tokens) en tu API. Es **crítica para la seguridad** de tu aplicación.

## ⚠️ Requisitos

- **Longitud mínima:** 64 caracteres
- **Aleatoria y única**
- **Nunca compartirla públicamente**
- **Diferente para cada entorno** (desarrollo, staging, producción)

---

## 🛠️ Métodos para Generar

### Opción 1: Python (Recomendado)

```bash
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

**Resultado ejemplo:**
```
Xk9vB2nW3fP8jL4mR6qT1sY7uC5eH0gD9aI3bN8oM4pQ2wE6rV5tZ1xF7yU0hA3k
```

---

### Opción 2: OpenSSL

```bash
openssl rand -base64 64
```

**Resultado ejemplo:**
```
2eH8jK4mN6pR1sT5uW7xY0zB3cD9eF2gI4kL6nO8qS1tV3wX5yZ7aB0cD2eF4gH6
```

---

### Opción 3: PowerShell (Windows)

```powershell
[Convert]::ToBase64String((1..64 | ForEach-Object { Get-Random -Maximum 256 }))
```

**Resultado ejemplo:**
```
jL3nP6rT9uW2xZ5cF8hK1mO4qS7tV0yB3eG6iL9nQ2sU5wX8aD1fH4kM7pR0tV3
```

---

### Opción 4: Node.js

```bash
node -e "console.log(require('crypto').randomBytes(64).toString('base64'))"
```

---

### Opción 5: Online (⚠️ Solo para desarrollo)

**NO RECOMENDADO para producción:**
- https://generate-secret.vercel.app/64
- https://randomkeygen.com/

---

## 📝 Usar la SECRET_KEY

### 1. Genera tu clave

Ejecuta uno de los comandos de arriba y **copia el resultado completo**.

### 2. Actualiza tu `.env`

Abre el archivo `.env` y reemplaza la línea:

```env
SECRET_KEY=your-secret-key-here-change-in-production
```

Por tu clave generada:

```env
SECRET_KEY=Xk9vB2nW3fP8jL4mR6qT1sY7uC5eH0gD9aI3bN8oM4pQ2wE6rV5tZ1xF7yU0hA3k
```

### 3. Guarda el archivo

¡Listo! Tu API ahora usa una clave segura.

---

## ✅ Verificar que Funciona

Después de actualizar la `SECRET_KEY`:

1. **Reinicia tu API:**
   ```bash
   docker-compose restart api
   ```

2. **Prueba el login:**
   ```bash
   curl -X POST http://localhost:8000/api/auth/login \
     -H "Content-Type: application/json" \
     -d '{"email":"admin@vuala.com","password":"admin123456"}'
   ```

3. **Deberías recibir un token JWT válido**

---

## 🔒 Buenas Prácticas de Seguridad

### ✅ HACER:
- ✅ Generar una nueva clave para cada entorno
- ✅ Usar al menos 64 caracteres
- ✅ Mantener la clave en `.env` (que está en `.gitignore`)
- ✅ Cambiar la clave si se compromete
- ✅ Usar métodos de generación seguros (Python, OpenSSL)

### ❌ NO HACER:
- ❌ Compartir tu `SECRET_KEY` en GitHub, Slack, Discord, etc.
- ❌ Usar claves predecibles como "123456" o "password"
- ❌ Usar la misma clave en desarrollo y producción
- ❌ Hardcodear la clave en el código
- ❌ Generar claves en servicios online para producción

---

## 🚨 Si tu SECRET_KEY se Compromete

### Pasos inmediatos:

1. **Genera una nueva clave:**
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(64))"
   ```

2. **Actualiza `.env` con la nueva clave**

3. **Reinicia la API:**
   ```bash
   docker-compose restart api
   ```

4. **Todos los tokens JWT existentes quedarán inválidos** (los usuarios tendrán que hacer login de nuevo)

5. **Revisa logs de acceso** para detectar actividad sospechosa

---

## 📊 Ejemplo Completo

```bash
# 1. Generar clave
$ python -c "import secrets; print(secrets.token_urlsafe(64))"
Xk9vB2nW3fP8jL4mR6qT1sY7uC5eH0gD9aI3bN8oM4pQ2wE6rV5tZ1xF7yU0hA3k

# 2. Editar .env
$ nano .env  # o code .env

# Antes:
SECRET_KEY=your-secret-key-here-change-in-production

# Después:
SECRET_KEY=Xk9vB2nW3fP8jL4mR6qT1sY7uC5eH0gD9aI3bN8oM4pQ2wE6rV5tZ1xF7yU0hA3k

# 3. Guardar y reiniciar
$ docker-compose restart api
```

---

## 🎯 Resumen Rápido

```bash
# Generar SECRET_KEY
python -c "import secrets; print(secrets.token_urlsafe(64))"

# Copiar resultado y pegar en .env
SECRET_KEY=<resultado_aqui>

# Reiniciar API
docker-compose restart api
```

---

**¡Tu API ahora está protegida con una clave segura!** 🔒
