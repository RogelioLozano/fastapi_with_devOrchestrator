# Getting Started

Follow these steps to set up and run the FastAPI application.

## Prerequisites

- Python 3.9 or higher
- pip (Python package manager)
- Docker and Docker Compose (optional, for PostgreSQL)
- Git (for cloning the repository)

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd fastapi_with_devOrchestrator
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
make install
# or
pip install -r requirements.txt
```

### 4. Create environment file

```bash
cp .env.example .env
```

## Running the Application

### Option 1: Full Development Environment (Recommended)

Start everything with one command:

```bash
make dev
```

This starts:

- PostgreSQL database (via Docker Compose)
- FastAPI server with auto-reload (http://localhost:8000)
- Test watcher that auto-runs tests on file changes
- MkDocs documentation server (http://localhost:8001)

### Option 2: SQLite Mode (No Docker)

If you don't have Docker installed:

```bash
make dev-sqlite
```

Uses file-based SQLite instead of PostgreSQL. Same functionality for local development.

### Option 3: Individual Services

```bash
# Terminal 1: Start database
make db-up

# Terminal 2: Start server
make run

# Terminal 3: Start tests watcher
make test-watch
```

## Accessing the API

### Swagger UI (Interactive API documentation)

When the server is running, visit: http://localhost:8000/docs

### ReDoc (Alternative API documentation)

Visit: http://localhost:8000/redoc

### API Root

Visit: http://localhost:8000

## First Request

### Using curl

Create an item:

```bash
curl -X POST "http://localhost:8000/api/v1/items/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Laptop",
    "price": 999.99,
    "is_offer": true
  }'
```

Retrieve all items:

```bash
curl "http://localhost:8000/api/v1/items/"
```

### Using Swagger UI

1. Open http://localhost:8000/docs
2. Click on the POST `/api/v1/items/` endpoint
3. Click "Try it out"
4. Enter the request body and click "Execute"

## Stopping the Application

From the terminal running `make dev`, press **Ctrl+C**. The orchestrator will gracefully stop all processes and clean up Docker resources.

## Common Commands

| Command           | Purpose                          |
| ----------------- | -------------------------------- |
| `make dev`        | Full environment with PostgreSQL |
| `make dev-sqlite` | Full environment with SQLite     |
| `make run`        | FastAPI server only              |
| `make test`       | Run all tests                    |
| `make test-watch` | Auto-run tests on changes        |
| `make lint`       | Check code quality               |
| `make format`     | Auto-format code                 |
| `make clean`      | Remove cache files               |

## Troubleshooting

### Port 8000 already in use

```bash
lsof -ti:8000 | xargs kill -9
```

### Docker not available

Use SQLite mode instead:

```bash
make dev-sqlite
```

### Port 5432 (PostgreSQL) already in use

```bash
make db-down
```

Then retry:

```bash
make dev
```

### Dependencies not installed

```bash
make install
```

### Virtual environment not activated

```bash
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows
```

## Next Steps

- Read the [API Reference](api-reference.md) to understand available endpoints
- Check the [Development Guide](development.md) for development tips and workflows
- Explore the API with [Swagger UI](http://localhost:8000/docs)
