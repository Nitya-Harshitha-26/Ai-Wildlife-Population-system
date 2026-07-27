# Wildlife Population Intelligence System - Backend API

Production-ready backend foundation for the Wildlife Population Intelligence System, built with FastAPI following Clean Architecture principles.

## Tech Stack

- **Python 3.12**
- **FastAPI** - Modern, fast web framework for building APIs
- **SQLAlchemy 2.x** - SQL toolkit and ORM with async support
- **Alembic** - Database migration tool
- **PostgreSQL + PostGIS** - Relational database with geospatial extensions
- **MongoDB** - Document database for unstructured data
- **Redis** - In-memory data store for caching and sessions
- **Pydantic v2** - Data validation using Python type annotations
- **Docker & Docker Compose** - Containerization and orchestration

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # Application entry point
│   ├── api/                    # API layer
│   │   ├── __init__.py
│   │   ├── deps.py             # Dependency injection
│   │   └── v1/                 # API version 1
│   │       ├── __init__.py
│   │       ├── router.py       # API v1 router
│   │       └── endpoints/       # API endpoints
│   │           ├── __init__.py
│   │           └── health.py   # Health check endpoint
│   ├── core/                   # Core application components
│   │   ├── __init__.py
│   │   ├── config.py           # Configuration management
│   │   ├── logging.py          # Logging configuration
│   │   └── exceptions.py       # Custom exceptions
│   ├── db/                     # Database layer
│   │   ├── __init__.py
│   │   ├── session.py          # SQLAlchemy session management
│   │   ├── mongodb.py          # MongoDB connection
│   │   ├── redis.py            # Redis connection
│   │   └── models.py           # SQLAlchemy ORM models
│   ├── repositories/           # Repository layer (data access)
│   │   ├── __init__.py
│   │   └── base.py            # Base repository class
│   ├── services/               # Service layer (business logic)
│   │   ├── __init__.py
│   │   └── base.py            # Base service class
│   ├── middleware/             # Custom middleware
│   │   ├── __init__.py
│   │   ├── logging.py         # Request/response logging
│   │   └── error_handler.py   # Global error handling
│   ├── utils/                  # Utility functions
│   │   ├── __init__.py
│   │   ├── datetime.py        # Date/time utilities
│   │   └── pagination.py      # Pagination utilities
│   └── constants/              # Application constants
│       ├── __init__.py
│       ├── roles.py            # Role constants
│       └── status.py           # Status constants
├── alembic/                    # Database migrations
│   ├── versions/
│   └── env.py
├── tests/                      # Test suite
├── .env.example                # Environment variables template
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Setup Instructions

### Prerequisites

- Python 3.12 or higher
- PostgreSQL 15 with PostGIS extension
- MongoDB 7.0
- Redis 7
- Docker and Docker Compose (optional)

### Local Development Setup

1. **Clone the repository**
   ```bash
   cd backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Start infrastructure services**
   ```bash
   docker-compose up postgres mongodb redis
   ```

6. **Run database migrations**
   ```bash
   alembic upgrade head
   ```

7. **Start the application**
   ```bash
   python main.py
   ```

The API will be available at `http://localhost:8000`

### Docker Setup

1. **Build and start all services**
   ```bash
   docker-compose up --build
   ```

2. **Run database migrations**
   ```bash
   docker-compose exec backend alembic upgrade head
   ```

3. **Access the API**
   - API: `http://localhost:8000`
   - Health Check: `http://localhost:8000/api/v1/health/`
   - API Documentation: `http://localhost:8000/docs` (debug mode only)

## Configuration

Configuration is managed through environment variables. See `.env.example` for all available options.

Key configuration files:
- `app/core/config.py` - Configuration management using Pydantic Settings
- `.env` - Environment variables (not committed to git)

## Database Migrations

Alembic is used for database migrations.

### Create a new migration
```bash
alembic revision --autogenerate -m "description"
```

### Apply migrations
```bash
alembic upgrade head
```

### Rollback migration
```bash
alembic downgrade -1
```

## API Endpoints

### Health Check
- `GET /api/v1/health/` - Comprehensive health check
- `GET /api/v1/health/readiness` - Readiness check
- `GET /api/v1/health/liveness` - Liveness check

### API Documentation
- Swagger UI: `/docs` (debug mode only)
- ReDoc: `/redoc` (debug mode only)
- OpenAPI JSON: `/openapi.json` (debug mode only)

## Architecture

The backend follows **Clean Architecture** principles:

1. **API Layer** (`app/api/`) - HTTP endpoints and request/response handling
2. **Service Layer** (`app/services/`) - Business logic
3. **Repository Layer** (`app/repositories/`) - Data access
4. **Database Layer** (`app/db/`) - Database connections and models
5. **Core Layer** (`app/core/`) - Configuration, logging, exceptions

## Logging

Logging is configured in `app/core/logging.py` with support for:
- JSON format for production
- Text format for development
- Structured logging with contextual information
- Request/response logging middleware

## Error Handling

Custom exceptions are defined in `app/core/exceptions.py`:
- `ValidationError` - Input validation errors (422)
- `NotFoundError` - Resource not found (404)
- `ConflictError` - Resource conflicts (409)
- `AuthenticationError` - Authentication failures (401)
- `AuthorizationError` - Authorization failures (403)
- `RateLimitError` - Rate limit exceeded (429)
- `DatabaseError` - Database operation failures (500)
- `ExternalServiceError` - External service failures (502)

## Testing

Run the test suite:
```bash
pytest
```

Run tests with coverage:
```bash
pytest --cov=app --cov-report=html
```

## Development Tools

### Code Formatting
```bash
black app/
isort app/
```

### Linting
```bash
flake8 app/
```

### Type Checking
```bash
mypy app/
```

## Production Deployment

1. Set `DEBUG=false` and `ENVIRONMENT=production` in environment variables
2. Use strong secrets for JWT_SECRET_KEY
3. Configure CORS origins appropriately
4. Enable SSL/TLS
5. Use a production WSGI server (Gunicorn with Uvicorn workers)
6. Set up proper monitoring and logging
7. Configure database backups
8. Use a production-grade Redis instance

## License

[Your License Here]
