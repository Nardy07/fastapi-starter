# FastAPI Starter

[![CI/CD](https://github.com/Nardy07/fastapi-starter/actions/workflows/ci.yml/badge.svg)](https://github.com/Nardy07/fastapi-starter/actions/workflows/ci.yml)
[![codecov](https://codecov.io/gh/Nardy07/fastapi-starter/branch/main/graph/badge.svg)](https://codecov.io/gh/Nardy07/fastapi-starter)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688.svg)](https://fastapi.tiangolo.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A production-ready FastAPI starter template with authentication, database, tests, and CI/CD.

## Features

- **FastAPI** - Modern, fast web framework for building APIs
- **SQLAlchemy 2.0** - Async ORM with PostgreSQL
- **Alembic** - Database migrations
- **JWT Authentication** - Secure token-based auth with bcrypt password hashing
- **Pydantic v2** - Data validation and settings management
- **Pytest** - Comprehensive test suite with fixtures
- **Ruff** - Fast Python linter and formatter
- **MyPy** - Static type checking
- **Pre-commit** - Git hooks for code quality
- **GitHub Actions** - CI/CD pipeline with PostgreSQL & Redis
- **Docker** - Multi-stage build for production
- **Structlog** - Structured logging

## Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL 16+
- Redis 7+ (optional: stores rate-limit counters so they are shared across workers; without it, limits are kept per process)

### Local Development

1. **Clone and navigate:**
   ```bash
   git clone https://github.com/Nardy07/fastapi-starter.git
   cd fastapi-starter
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -e ".[dev]"
   pre-commit install
   ```

4. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

5. **Start services (Docker):**
   ```bash
   docker-compose up -d postgres redis
   ```

6. **Run migrations** (required: the app never creates tables itself, so the schema always comes from Alembic):
   ```bash
   alembic upgrade head
   ```

7. **Start development server:**
   ```bash
   uvicorn app.main:app --reload
   ```

8. **Open API docs:** http://localhost:8000/docs

### Docker Development

```bash
docker-compose up --build
```

### Running Tests

```bash
# All tests with coverage
pytest --cov=app --cov-report=term-missing

# Specific test file
pytest tests/test_auth.py -v

# Watch mode
pytest-watch
```

### Code Quality

```bash
# Lint
ruff check app tests

# Format
ruff format app tests

# Type check
mypy app

# Pre-commit (all checks)
pre-commit run --all-files
```

## Project Structure

```
fastapi-starter/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── auth.py      # Authentication endpoints
│   │       └── tasks.py     # Task CRUD endpoints
│   ├── core/
│   │   ├── config.py        # Pydantic settings
│   │   └── security.py      # JWT, password hashing
│   ├── db/
│   │   └── session.py       # Database session management
│   ├── models/
│   │   ├── user.py          # User model
│   │   └── task.py          # Task model
│   ├── schemas/
│   │   ├── auth.py          # Auth schemas
│   │   ├── user.py          # User schemas
│   │   └── task.py          # Task schemas
│   ├── services/
│   │   ├── user_service.py  # User business logic
│   │   └── task_service.py  # Task business logic
│   └── main.py              # FastAPI app factory
├── alembic/                 # Database migrations
├── tests/
│   ├── conftest.py          # Pytest fixtures
│   ├── test_auth.py         # Auth tests
│   └── test_tasks.py        # Task tests
├── .github/workflows/       # CI/CD pipeline
├── docker-compose.yml       # Local development
├── docker-compose.prod.yml  # Production
├── Dockerfile               # Multi-stage build
├── pyproject.toml           # Project config
└── README.md
```

## API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register new user |
| POST | `/api/v1/auth/login` | Login, get JWT token |
| GET | `/api/v1/auth/me` | Get current user |
| POST | `/api/v1/auth/logout` | Logout (client-side) |

### Tasks (Protected)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/tasks` | Create task |
| GET | `/api/v1/tasks` | List tasks (paginated, filterable) |
| GET | `/api/v1/tasks/{id}` | Get task |
| PATCH | `/api/v1/tasks/{id}` | Update task |
| DELETE | `/api/v1/tasks/{id}` | Delete task |

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `APP_NAME` | Application name | `fastapi-starter` |
| `APP_ENV` | Environment (development/production) | `development` |
| `DEBUG` | Enable debug mode | `true` |
| `SECRET_KEY` | JWT secret (min 32 chars) | **Required** |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiry | `30` |
| `DATABASE_URL` | PostgreSQL async URL | **Required** |
| `DATABASE_ECHO` | Log SQL queries | `false` |
| `REDIS_URL` | Redis URL | `redis://localhost:6379/0` |
| `BACKEND_CORS_ORIGINS` | Allowed CORS origins | `["http://localhost:3000"]` |
| `RATE_LIMIT_ENABLED` | Enforce rate limits | `true` |
| `RATE_LIMIT_AUTH` / `RATE_LIMIT_API` / `RATE_LIMIT_HEALTH` | Limits for auth routes, other API routes, `/health` | `5/minute` / `100/minute` / `60/minute` |
| `RATE_LIMIT_STORAGE_URI` | Where counters are stored (empty means `REDIS_URL`) | empty |

Rate limits are counted per user for requests with a valid token, and per client IP otherwise.

With `APP_ENV=production` the app refuses to start if `DEBUG` is true or `SECRET_KEY` is one of the placeholder keys in this repo. Generate a key with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

## Deployment

### Render (Recommended)

1. Push to GitHub
2. Connect repo to [Render](https://render.com)
3. Add environment variables
4. Use `docker-compose.prod.yml` or the Dockerfile
5. Set deploy hook in GitHub Actions secrets

### Manual Docker

```bash
# Build
docker build -t fastapi-starter .

# Run with docker-compose
docker-compose -f docker-compose.prod.yml up -d
```

## License

MIT License - see [LICENSE](LICENSE) for details.
