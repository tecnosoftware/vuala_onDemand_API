# 🔥 Guía Rápida de Hot-Reload con Docker

## ✅ Configuración Completada

El proyecto YA está configurado para **recarga automática** de código sin reiniciar Docker.

---

## 🚀 Cómo Usar

### 1. Inicia Docker (solo una vez)

```bash
docker-compose up
```

O en segundo plano:
```bash
docker-compose up -d
```

### 2. Edita tu código normalmente

```python
# Ejemplo: app/routes/user_routes.py

@router.get("/test")
def test_endpoint():
    return {"message": "¡Hola desde hot-reload!"}  # Edita esto
```

### 3. Guarda el archivo (Ctrl+S)

### 4. ¡Listo! 🎉

**El servidor se recarga automáticamente en 1-2 segundos.**

Verás en los logs:
```
INFO:     Detected file change in '/app/app/routes/user_routes.py'
INFO:     Reloading...
INFO:     Application startup complete.
```

---

## 📋 Demo Rápida

### Prueba el hot-reload ahora:

**1. Inicia Docker:**
```bash
docker-compose up
```

**2. Abre:** `app/routes/health_routes.py`

**3. Edita el mensaje:**
```python
@router.get("/health")
def health_check():
    return {
        "status": "ok",
        "message": "¡Hot-reload funciona! 🔥"  # Cambia este mensaje
    }
```

**4. Guarda (Ctrl+S)**

**5. Prueba en el navegador:**
```
http://localhost:8000/api/health
```

**¡Deberías ver tu mensaje actualizado sin reiniciar Docker!**

---

## 🔍 Ver Logs en Tiempo Real

```bash
docker-compose logs -f api
```

Deberías ver:
```
INFO:     Will watch for changes in these directories: ['/app/app']
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Started reloader process using WatchFiles
```

---

## ✅ Archivos que se Recargan Automáticamente

### SÍ se recargan (sin reiniciar):
- ✅ `app/**/*.py` - Cualquier archivo Python
- ✅ Rutas, controladores, servicios, schemas
- ✅ Modelos, dependencies, utils

### NO se recargan (necesitas reiniciar):
- ❌ `requirements.txt` - Nuevas dependencias
- ❌ `.env` - Variables de entorno
- ❌ `Dockerfile` - Configuración de Docker
- ❌ `docker-compose.yml` - Configuración de compose

---

## 🔄 Si Cambias Dependencies

```bash
# 1. Edita requirements.txt
nano requirements.txt

# 2. Reconstruye
docker-compose up --build
```

---

## 🔄 Si Cambias Variables de Entorno (.env)

```bash
# 1. Edita .env
nano .env

# 2. Reinicia
docker-compose restart api
```

---

## 🐛 Troubleshooting

### Problema: "Los cambios no se aplican"

**Solución 1:** Verifica que Docker esté corriendo
```bash
docker ps
```

**Solución 2:** Verifica los logs
```bash
docker-compose logs -f api
```

**Solución 3:** Reinicia el contenedor
```bash
docker-compose restart api
```

**Solución 4:** Reconstruye desde cero
```bash
docker-compose down
docker-compose build --no-cache
docker-compose up
```

### Problema: "Error: Address already in use"

**El puerto 8000 ya está en uso.**

**Solución en PowerShell:**
```powershell
Get-Process -Id (Get-NetTCPConnection -LocalPort 8000).OwningProcess | Stop-Process
```

**Luego:**
```bash
docker-compose up
```

### Problema: "Module not found"

**Instalaste una dependencia nueva pero olvidaste reconstruir.**

**Solución:**
```bash
docker-compose up --build
```

---

## 💡 Tips de Productividad

### 1. Usa logs en split screen

**Terminal 1:**
```bash
docker-compose up
```

**Terminal 2:**
```bash
# Trabajo normal en tu código
```

### 2. Logs solo de errores

```bash
docker-compose logs -f api | grep ERROR
```

### 3. Restart rápido

```bash
docker-compose restart api && docker-compose logs -f api
```

### 4. Alias útiles (opcional)

Agrega a tu `.bashrc` o `.zshrc`:

```bash
alias dup='docker-compose up'
alias ddown='docker-compose down'
alias drestart='docker-compose restart api'
alias dlogs='docker-compose logs -f api'
alias dbuild='docker-compose build --no-cache'
```

---

## 📊 Workflow Típico de Desarrollo

```bash
# 1. Iniciar Docker (mañana)
docker-compose up -d

# 2. Trabajar todo el día editando código
# (hot-reload automático cada vez que guardas)

# 3. Ver logs cuando necesites
docker-compose logs -f api

# 4. Si instalas una dependencia nueva
docker-compose up --build

# 5. Cerrar Docker (fin del día)
docker-compose down
```

---

## 🎯 Ventajas del Hot-Reload

✅ **Desarrollo más rápido** - No esperas a que Docker reinicie  
✅ **Menos comandos** - Solo editas y guardas  
✅ **Menos errores** - Ves los cambios inmediatamente  
✅ **Mejor experiencia** - Workflow similar a desarrollo local  

---

## 📚 Recursos Adicionales

- **Uvicorn Docs:** https://www.uvicorn.org/#command-line-options
- **Docker Volumes:** https://docs.docker.com/storage/volumes/
- **FastAPI Development:** https://fastapi.tiangolo.com/deployment/docker/

---

## ✨ ¡Eso es Todo!

Ya tienes hot-reload configurado. 

**Workflow:**
1. `docker-compose up`
2. Edita código
3. Guarda (Ctrl+S)
4. ✅ ¡Cambios aplicados!

**¡Happy coding!** 🚀
