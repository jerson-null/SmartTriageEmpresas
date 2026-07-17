# Help Desk Empresarial API

API REST en **FastAPI** para un sistema de mesa de ayuda empresarial con
clasificación automática de incidencias mediante **Google Gemini**.

---

## 🗂️ Estructura del proyecto

```
ProyectoEmpresas/
├── app/
│   ├── __init__.py
│   ├── main.py                        ← Punto de entrada FastAPI
│   ├── core/
│   │   ├── config.py                  ← Variables de entorno (pydantic-settings)
│   │   └── database.py                ← Motor async SQLAlchemy + asyncpg
│   ├── models/
│   │   ├── enums.py                   ← Enums Python ↔ ENUM nativos Postgres
│   │   └── models.py                  ← Modelos SQLAlchemy (una clase por tabla)
│   ├── schemas/
│   │   └── schemas.py                 ← Schemas Pydantic v2 (request / response)
│   ├── services/
│   │   ├── ia_clasificador.py         ← Integración Gemini + parseo seguro de JSON
│   │   └── services.py                ← Lógica de negocio (auth, tickets, soporte...)
│   └── routers/
│       ├── auth.py                    ← POST /login
│       ├── empresas.py                ← POST /empresas
│       ├── areas.py                   ← POST /areas
│       ├── categorias.py              ← POST /categorias
│       ├── usuarios.py                ← POST /usuarios
│       ├── soporte.py                 ← PATCH /soporte/{id}/area-responsable|activo
│       └── tickets.py                 ← POST /tickets  |  PATCH /tickets/{id}/estado
├── init_db.sql                        ← DDL completo: tablas, ENUMs, trigger, datos
├── requirements.txt
├── .env.example
└── README.md
```

---

## ⚙️ Configuración inicial

### 1. Clonar y crear entorno virtual
```bash
cd ProyectoEmpresas
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Variables de entorno
```bash
cp .env.example .env
# Edita .env con tu cadena de conexión y tu API key de Gemini
```

Contenido de `.env`:
```env
DATABASE_URL=postgresql+asyncpg://usuario:password@localhost:5432/helpdesk_db
GEMINI_API_KEY=AIza...
```

### 3. Crear la base de datos en PostgreSQL
```bash
psql -U postgres -c "CREATE DATABASE helpdesk_db;"
psql -U postgres -d helpdesk_db -f init_db.sql
```

---

## 🚀 Ejecutar el servidor

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Documentación interactiva disponible en:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## 📡 Endpoints

| Método  | Ruta                                    | Descripción                                       |
|---------|-----------------------------------------|---------------------------------------------------|
| `POST`  | `/login`                                | Iniciar sesión (devuelve tipo Empleado/Técnico)   |
| `POST`  | `/tickets`                              | Crear ticket con clasificación automática por IA  |
| `PATCH` | `/tickets/{idTicket}/estado`            | Cambiar estado + registrar en HistorialTicket     |
| `POST`  | `/usuarios`                             | Crear usuario (password hasheado con bcrypt)      |
| `PATCH` | `/soporte/{idSoporte}/area-responsable` | Cambiar flag `responsable` del técnico            |
| `PATCH` | `/soporte/{idSoporte}/activo`           | Activar / desactivar técnico                      |
| `POST`  | `/empresas`                             | Crear empresa                                     |
| `POST`  | `/areas`                                | Crear área dentro de una empresa                  |
| `POST`  | `/categorias`                           | Crear categoría de ticket                         |

---

## 🤖 Clasificación automática (Gemini)

Al crear un ticket, el backend:
1. Envía la descripción a **Gemini 1.5 Flash** con un prompt estructurado.
2. Parsea el JSON de respuesta (maneja bloques markdown, JSON inválido, etc.).
3. Valida que categoría, área y prioridad estén dentro de los valores permitidos.
4. Usa **fallback seguro** (`Mesa de Ayuda / Soporte / BAJA`) si Gemini falla.

Ejemplo de respuesta del clasificador:
```json
{
  "categoria": "Redes",
  "area": "Redes",
  "prioridad": "ALTA",
  "confianza": 91.5,
  "justificacion": "El usuario reporta pérdida total de conectividad..."
}
```

---

## 🔒 Seguridad

- Las contraseñas se almacenan con **bcrypt** vía `passlib`.
- No se usa JWT en esta versión (sesión simple por diseño).
- Las variables sensibles (`DATABASE_URL`, `GEMINI_API_KEY`) están en `.env`, **nunca hardcodeadas**.

---

## 🗄️ Notas sobre el trigger de PostgreSQL

El campo `numeroTicket` (formato `TKT-0001`) **se genera automáticamente
mediante un trigger `BEFORE INSERT`** definido en `init_db.sql`.
El backend no necesita calcularlo; simplemente lee el valor después del `INSERT`.

---

## 📋 Reglas de negocio destacadas

- Un **Técnico** es un usuario que tiene un registro en la tabla `Soporte`.
- Al crear un ticket, el sistema asigna automáticamente el técnico **responsable y activo**
  del área resuelta por la IA.
- Cada cambio de estado genera una fila en `HistorialTicket` con estado anterior y nuevo.
- Si no existe un técnico disponible para el área, `idSoporte` queda `NULL`.
