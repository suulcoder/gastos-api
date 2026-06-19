# gastos-api

API REST para el mini gestor de gastos personales, construida con **FastAPI** y **SQLite**.

## Requisitos

- Python 3.12+
- pip o [uv](https://docs.astral.sh/uv/) (recomendado)

## Instalación

```bash
# Clonar y entrar al directorio
cd gastos-api

# Crear entorno virtual e instalar dependencias
python -m venv .venv
source .venv/bin/activate        # Linux/macOS
# .venv\Scripts\activate         # Windows

pip install -e ".[dev]"

# O con uv (más rápido):
# uv sync
```

## Variables de entorno

Copia `.env.example` y ajusta si es necesario:

```bash
cp .env.example .env
```

| Variable | Default | Descripción |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./gastos.db` | URL de conexión a la base de datos |
| `CORS_ORIGINS` | `http://localhost:5173,...` | Orígenes permitidos (comma-separated) |
| `SEED_ON_STARTUP` | `true` | Carga datos de ejemplo si la BD está vacía |

## Arrancar el servidor

```bash
PYTHONPATH=src uvicorn app.main:app --reload
```

El servidor estará disponible en `http://localhost:8000`.

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health check**: http://localhost:8000/health

## Ejecutar tests

```bash
PYTHONPATH=src pytest tests/ -v
```

## Estructura del proyecto

```
src/app/
├── main.py              # Entry point
├── core/
│   ├── config.py        # Configuración (pydantic-settings)
│   ├── database.py      # Motor SQLAlchemy y sesión
│   └── exceptions.py    # Helpers de HTTPException
└── expenses/
    ├── router.py        # Endpoints HTTP (thin)
    ├── schemas.py       # Modelos Pydantic (validación I/O)
    ├── models.py        # Modelo SQLAlchemy
    ├── service.py       # Lógica de negocio
    ├── repository.py    # Acceso a datos
    └── constants.py     # Categorías permitidas
tests/
└── expenses/
    ├── test_create.py       # CRUD y validaciones
    ├── test_list_filters.py # Filtros y rangos de fecha
    └── test_summary.py      # Cálculo de totales
```

## Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| `GET` | `/api/v1/expenses` | Listar gastos (filtros: `category`, `date_from`, `date_to`) |
| `POST` | `/api/v1/expenses` | Crear gasto |
| `GET` | `/api/v1/expenses/{id}` | Obtener un gasto |
| `PUT` | `/api/v1/expenses/{id}` | Editar gasto |
| `DELETE` | `/api/v1/expenses/{id}` | Eliminar gasto |
| `GET` | `/api/v1/expenses/summary` | Resumen total + desglose por categoría |
| `GET` | `/api/v1/expenses/meta/categories` | Lista de categorías válidas |
| `GET` | `/health` | Health check |

## Decisiones técnicas

**¿Por qué SQLite?**
La prueba pide persistencia sencilla sin infraestructura extra. SQLite es suficiente para este caso de uso y permite arrancar con un solo comando, sin necesidad de un servidor de base de datos.

**¿Por qué SQLAlchemy 2.0 y no un ORM más ligero?**
SQLAlchemy 2.0 ofrece una API limpia con typed queries y es el estándar en proyectos FastAPI de producción. La diferencia de complejidad vs `sqlite3` nativo se compensa con la capacidad de migrar a PostgreSQL/MySQL sin cambiar el código de negocio.

**Arquitectura router → service → repository**
Thin routers que solo manejan HTTP; la lógica de negocio (validaciones de rango de fechas, manejo de 404, etc.) vive en `service.py`; las queries en `repository.py`. Esto facilita el testing unitario de cada capa por separado.

**¿Por qué `int` como PK en lugar de UUID?**
Para una aplicación de usuario único sin requisitos de distribución, el autoincrement entero es más simple, ocupa menos espacio y facilita la depuración. Un UUID sería preferible si hubiera sincronización entre dispositivos o múltiples tenants.

## Qué mejoraría con más tiempo

- Paginación en `GET /expenses` (limit/offset o cursor-based)
- Alembic para migraciones versionadas de la BD
- Autenticación (OAuth2/JWT) con multi-tenant
- Docker Compose compartido con `gastos-web`
- CI/CD con GitHub Actions (lint, tests, build)
- Logging estructurado (JSON) con correlación de requests
- Rate limiting y validación de Content-Type
