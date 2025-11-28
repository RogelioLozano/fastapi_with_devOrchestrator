# Modern FastAPI Application

A production-ready FastAPI application with best practices and modern tooling.

## Features

- ✨ FastAPI with Uvicorn
- 🔧 Pydantic v2 for data validation
- 🗂️ Organized project structure
- 🧪 Testing with pytest and httpx
- 📝 Type hints with mypy
- 🎨 Code formatting with black and isort
- 🔍 Linting with ruff
- ⚙️ Environment configuration with pydantic-settings
- 🔐 CORS middleware

## Project Structure

```
.
├── app/                      # Main application package
│   ├── api/                  # API routes
│   │   └── v1/
│   │       └── items.py      # Items endpoints
│   ├── schemas/              # Pydantic schemas
│   │   └── item.py
│   ├── config.py             # Configuration settings
│   └── main.py               # Application factory
├── tests/                    # Test suite
│   ├── test_main.py
│   └── test_items.py
├── .env                      # Environment variables
├── .gitignore
├── Makefile                  # Development commands
├── README.md
├── pyproject.toml           # Project configuration
└── requirements.txt         # Python dependencies
```

## Installation

1. **Create and activate virtual environment** (already done):

   ```bash
   source venv/bin/activate
   ```

2. **Install dependencies**:
   ```bash
   make install
   # or
   pip install -r requirements.txt
   ```

## Development

### Quick Start with Dev Orchestrator

Start the entire development environment (database, server, and tests) with a single command:

```bash
make dev
```

This orchestrates:

- **PostgreSQL database** (via Docker Compose)
- **FastAPI server** with auto-reload
- **Test watcher** that auto-runs tests on file changes
- **Documentation server** for API docs

The API will be available at `http://localhost:8000`

### SQLite Mode (No Docker)

If you don't have Docker installed, run with SQLite:

```bash
make dev-sqlite
```

### Run the application individually

```bash
make run
# or
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

For more development workflow options and detailed instructions, see [DEV_WORKFLOW.md](DEV_WORKFLOW.md).

### API Documentation

- **Swagger UI**: http://127.0.0.1:8000/docs
- **ReDoc**: http://127.0.0.1:8000/redoc

### Run tests

```bash
make test
# or
pytest -v
```

Watch mode (auto-run tests on changes):

```bash
make test-watch
# or
ptw --runner pytest -v
```

### Linting

```bash
make lint
# or
ruff check .
mypy app/
```

### Format code

```bash
make format
# or
black .
isort .
```

## Available Endpoints

### Root

- `GET /` - Welcome message
- `GET /health` - Health check

### Items API (v1)

- `POST /api/v1/items/` - Create a new item
- `GET /api/v1/items/` - List all items
- `GET /api/v1/items/{item_id}` - Get a specific item
- `PUT /api/v1/items/{item_id}` - Update an item
- `DELETE /api/v1/items/{item_id}` - Delete an item

## Dev Server Orchestrator

This project includes a **development server orchestrator** (`devServer.py`) that manages multiple concurrent processes similar to Node.js `concurrently`:

### Key Features

- 🐳 **Automatic Docker/PostgreSQL startup** with fallback to SQLite
- ⚡ **Auto-reload server** that restarts on code changes
- 🧪 **Auto-running tests** that re-run on file changes
- 📚 **Documentation server** for browsing API docs
- 🎨 **Colored process output** with timestamps
- 🛡️ **Graceful shutdown** on Ctrl+C with proper cleanup

### Make Targets

| Command           | Purpose                          |
| ----------------- | -------------------------------- |
| `make dev`        | Full environment with PostgreSQL |
| `make dev-sqlite` | Full environment with SQLite     |
| `make dev-no-db`  | FastAPI + tests (no database)    |
| `make db-up`      | Start PostgreSQL only            |
| `make db-down`    | Stop PostgreSQL                  |
| `make test-watch` | Auto-run tests on changes        |

For comprehensive development workflow documentation, see [DEV_WORKFLOW.md](DEV_WORKFLOW.md).

## Example Usage

### Create an item

```bash
curl -X POST "http://127.0.0.1:8000/api/v1/items/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Laptop",
    "price": 999.99,
    "is_offer": true
  }'
```

### List items

```bash
curl "http://127.0.0.1:8000/api/v1/items/"
```

### Get a specific item

```bash
curl "http://127.0.0.1:8000/api/v1/items/{item_id}"
```

## Environment Variables

See `.env.example` for available configuration options:

- `APP_NAME` - Application name
- `APP_VERSION` - Application version
- `ENVIRONMENT` - Environment (development/production)
- `DEBUG` - Debug mode
- `UVICORN_HOST` - Server host
- `UVICORN_PORT` - Server port
- `DATABASE_URL` - Database connection string

## Tech Stack

- **Framework**: FastAPI 0.122.0
- **ASGI Server**: Uvicorn 0.38.0
- **Validation**: Pydantic 2.12.5
- **Testing**: pytest 8.4.2
- **Linting**: ruff 0.14.6, mypy 1.18.2
- **Formatting**: black 25.11.0, isort 6.1.0
- **ORM**: SQLAlchemy 2.0.44 (for future database integration)

## License

MIT
