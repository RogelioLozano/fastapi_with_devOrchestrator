# Development Guide

Everything you need to know about developing with this FastAPI application.

## Development Environment Setup

### Full Development Environment (Recommended)

```bash
make dev
```

This orchestrates:

- PostgreSQL database (via Docker Compose)
- FastAPI server with auto-reload
- Test watcher for auto-running tests
- MkDocs documentation server

Press **Ctrl+C** to stop everything gracefully.

### SQLite Mode (No Docker)

```bash
make dev-sqlite
```

Use this if you don't have Docker installed. Uses file-based SQLite for development.

### Individual Services

```bash
# Terminal 1: Database
make db-up

# Terminal 2: Server
make run

# Terminal 3: Tests
make test-watch
```

## Workflow: Test-Driven Development

1. **Start dev environment**
   ```bash
   make dev
   ```

2. **Modify code or tests**
   - Edit files in your editor
   - Tests automatically run on changes

3. **Watch for test results**
   - The test watcher shows results in real-time

4. **Make code changes**
   - FastAPI server auto-reloads on file changes
   - Tests re-run automatically

5. **Stop when done**
   - Press Ctrl+C to stop all processes gracefully

## Code Quality

### Linting

Check code quality with ruff and mypy:

```bash
make lint
```

Or run separately:

```bash
ruff check .
mypy app/
```

### Formatting

Auto-format code with black and isort:

```bash
make format
```

Or run separately:

```bash
black .
isort .
```

### Pre-commit Workflow

Run this before committing:

```bash
make format && make lint
```

## Testing

### Run All Tests

```bash
make test
# or
pytest -v
```

### Test in Watch Mode

```bash
make test-watch
# or
ptw --runner pytest -v
```

Tests automatically re-run when files change. Great for TDD!

### Run Specific Test

```bash
pytest -v tests/test_items.py
pytest -v tests/test_items.py::test_create_item
```

### Test with Coverage

```bash
pytest --cov=app --cov-report=html
```

## Debugging

### Print Debugging

```python
import logging

logger = logging.getLogger(__name__)
logger.info(f"Debug value: {value}")
```

### VS Code Debugger

Debug configurations available in `.vscode/launch.json`:

1. Press F5 to start debugger
2. Set breakpoints by clicking on line numbers
3. Step through code with debugger controls

### FastAPI Debug Mode

Server runs with reload enabled in dev mode:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Database Management

### Start Database Only

```bash
make db-up
```

### Stop Database

```bash
make db-down
```

### Reset Database

```bash
make db-down
make db-up
```

### Using SQLite

Database file: `assets/dev_db.sqlite`

To reset SQLite database, just delete the file and run:

```bash
make dev-sqlite
```

## Project Structure

```
app/
├── main.py              # Application factory
├── config.py            # Configuration settings
├── database.py          # Database setup
├── models/              # Database models
├── schemas/             # Pydantic schemas
├── handlers/            # Request handlers
└── api/
    └── v1/
        └── items.py     # Items endpoints

tests/
├── conftest.py          # Pytest configuration
├── test_main.py         # Main endpoint tests
└── test_items.py        # Items endpoint tests

assets/                 # Development/test databases
docs/                   # This documentation
```

## Adding New Endpoints

### 1. Create a schema

Create `app/schemas/my_item.py`:

```python
from pydantic import BaseModel

class MyItemSchema(BaseModel):
    name: str
    description: str
```

### 2. Create endpoint

Create `app/api/v1/my_items.py`:

```python
from fastapi import APIRouter
from app.schemas.my_item import MyItemSchema

router = APIRouter()

@router.post("/my-items/")
def create_my_item(item: MyItemSchema):
    return item
```

### 3. Register router

In `app/main.py`:

```python
from app.api.v1 import my_items

app.include_router(my_items.router, prefix="/api/v1")
```

### 4. Write tests

In `tests/test_my_items.py`:

```python
def test_create_my_item(client):
    response = client.post("/api/v1/my-items/", json={
        "name": "Test",
        "description": "Test item"
    })
    assert response.status_code == 200
```

## Common Commands Reference

| Command | Purpose |
|---------|---------|
| `make dev` | Full development environment |
| `make run` | Start FastAPI server only |
| `make test` | Run all tests once |
| `make test-watch` | Watch mode for tests |
| `make lint` | Code quality checks |
| `make format` | Auto-format code |
| `make clean` | Clean build artifacts |
| `make install` | Install dependencies |
| `make db-up` | Start PostgreSQL |
| `make db-down` | Stop PostgreSQL |

## Troubleshooting

### Tests not running?

Make sure pytest-watch is installed:

```bash
pip install pytest-watch
```

### Linting errors?

Auto-fix most issues:

```bash
make format
```

### Database connection issues?

Restart the database:

```bash
make db-down && make db-up
```

### Port already in use?

Kill the process using the port:

```bash
lsof -ti:8000 | xargs kill -9  # For port 8000
lsof -ti:5432 | xargs kill -9  # For port 5432
```

### Dependencies missing?

Reinstall dependencies:

```bash
pip install -r requirements.txt
```

## Performance Tips

- Use `make test-watch` for TDD - runs only relevant tests
- Use SQLite for quick local development iterations
- Test against PostgreSQL before deployment
- Use separate terminals for database, server, and tests
- Check `make lint` output regularly to catch issues early

## Environment Variables

See `.env.example` for available configuration:

```bash
APP_NAME=FastAPI Application
APP_VERSION=1.0.0
ENVIRONMENT=development
DEBUG=true
UVICORN_HOST=0.0.0.0
UVICORN_PORT=8000
DATABASE_URL=sqlite:///assets/dev_db.sqlite
```

Override variables when running:

```bash
DATABASE_URL=postgresql://user:pass@host/db make dev-no-db
```
