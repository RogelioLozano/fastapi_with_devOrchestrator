# Development Workflow Guide

This guide explains how to use the development orchestrator and manage your FastAPI application's development environment.

## Quick Start

### Full Development Environment (Recommended)

Start everything with a single command:

```bash
make dev
```

This will:

1. ✅ Start PostgreSQL container (via Docker)
2. ✅ Start FastAPI server with auto-reload on `http://localhost:8000`
3. ✅ Start test watcher that re-runs tests on file changes
4. ✅ Start documentation server on `http://localhost:8001` (if available)

**Press `Ctrl+C` to stop everything gracefully.**

### SQLite Mode (No Docker Required)

If you don't have Docker installed:

```bash
make dev-sqlite
```

This uses file-based SQLite instead of PostgreSQL:

- Database: `assets/dev_db.sqlite`
- Perfect for quick local development
- Same functionality as PostgreSQL for testing

### Development Without Database

If you want to run just the server (database already running elsewhere):

```bash
make dev-no-db
```

## Command Reference

### Development Targets

| Command           | Purpose                               |
| ----------------- | ------------------------------------- |
| `make dev`        | Full environment with PostgreSQL      |
| `make dev-sqlite` | Full environment with SQLite          |
| `make dev-no-db`  | FastAPI + tests watcher (no database) |

### Database Management

| Command        | Purpose                    |
| -------------- | -------------------------- |
| `make db-up`   | Start PostgreSQL container |
| `make db-down` | Stop PostgreSQL container  |

### Individual Services

| Command           | Purpose                           |
| ----------------- | --------------------------------- |
| `make run`        | FastAPI server only (auto-reload) |
| `make run-prod`   | Production server (4+ workers)    |
| `make test`       | Run tests once                    |
| `make test-watch` | Run tests in watch mode           |

### Code Quality

| Command       | Purpose                          |
| ------------- | -------------------------------- |
| `make lint`   | Run ruff and mypy                |
| `make format` | Format code with black and isort |
| `make clean`  | Clean cache files                |

## How the Dev Server Works

The `devServer.py` script is a Python equivalent of Node.js `concurrently`:

### Architecture

```
devServer.py
├── PostgreSQL (docker-compose up)
│   └── Waits for database readiness (30s timeout)
├── FastAPI (uvicorn with --reload)
│   └── Auto-restarts on code changes
├── pytest-watch (ptw)
│   └── Auto-runs tests on file changes
└── Documentation Server
    └── Static HTTP server on :8001
```

### Key Features

1. **Concurrent Process Management**

   - All processes run simultaneously
   - Graceful shutdown on `Ctrl+C`
   - Automatic cleanup of zombie processes

2. **Colored Output**

   - Each process has its own color prefix
   - Timestamped log lines
   - Easy to spot errors and warnings

3. **Intelligent Database Handling**

   - Auto-starts PostgreSQL if Docker available
   - Falls back to SQLite if Docker unavailable
   - Waits for database readiness before starting app
   - Can be skipped with `--no-db`

4. **Signal Handling**
   - Handles SIGINT (Ctrl+C)
   - Handles SIGTERM
   - Gracefully terminates all child processes
   - Stops docker-compose on exit

### Command-Line Options

```bash
python devServer.py [OPTIONS]

Options:
  --no-db       Skip database startup
  --sqlite      Use SQLite instead of PostgreSQL
  -v, --verbose Enable verbose output (useful for debugging)
```

## Environment Setup

### First Time Setup

```bash
# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
make install
```

### Verify Installation

```bash
# Check FastAPI is accessible
python -c "import fastapi; print(fastapi.__version__)"

# Check pytest-watch is installed
ptw --version
```

## Workflow Examples

### Example 1: Start Developing with PostgreSQL

```bash
# Terminal 1: Start everything
make dev

# Your terminal output will show:
# [database:14:30:22] Starting PostgreSQL via docker-compose...
# [database:14:30:25] docker-compose services started
# [database:14:30:27] Database is ready! ✓
# [FastAPI:14:30:27] Starting: uvicorn app.main:create_app --factory --reload...
# [pytest-watch:14:30:28] Starting: ptw --runner pytest -v
# [main:14:30:30] All processes started! Press Ctrl+C to stop
# [main:14:30:30] FastAPI: http://localhost:8000
# [main:14:30:30] API Docs: http://localhost:8000/docs

# Open API docs in browser
open http://localhost:8000/docs

# Tests run automatically on file changes
# Server restarts automatically on code changes
```

### Example 2: SQLite Development (No Docker)

```bash
# Start with SQLite
make dev-sqlite

# No need for Docker, same functionality
# Database stored in: assets/dev_db.sqlite
```

### Example 3: Just Test Development with Existing Database

```bash
# Terminal 1: Start database only
make db-up

# Terminal 2: Run tests in watch mode
make test-watch

# Tests automatically run on file changes
```

### Example 4: Production-Like Testing

```bash
# Terminal 1: Start all services
make dev

# Terminal 2: In another shell
# Test API endpoints
curl http://localhost:8000/docs
curl http://localhost:8000/health
```

## Debugging

### Verbose Mode

For detailed process output:

```bash
python devServer.py --verbose
```

### Check Process Status

The dev server shows process health:

- ✓ Process started successfully
- Error/red text = Process failed
- Process exited unexpectedly = Crash detected

### Common Issues

**Issue: "Docker not available"**

- Solution: Use `make dev-sqlite` or install Docker Desktop
- Fallback is automatic, checks will work fine

**Issue: "Database did not become ready"**

- Cause: PostgreSQL taking longer than 30 seconds to start
- Solution: Run `make db-up` separately first, then `make dev-no-db`

**Issue: "Port 8000 already in use"**

- Cause: Another process using the port
- Solution: `lsof -ti:8000 | xargs kill -9` then retry

**Issue: "Port 5432 already in use"**

- Cause: Another PostgreSQL instance running
- Solution: `make db-down` and retry

### Manual Process Management

If you need to run services separately:

```bash
# Terminal 1: Database
make db-up

# Terminal 2: FastAPI server
make run

# Terminal 3: Tests watcher
make test-watch

# When done:
make db-down
```

## Database Switching

### Using PostgreSQL

Edit `.env`:

```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/technical_challenge
```

Then:

```bash
make dev
```

### Using SQLite

Edit `.env`:

```env
DATABASE_URL=sqlite:///assets/dev_db.sqlite
```

Or simply:

```bash
make dev-sqlite
```

### Environment Variables

The dev server respects these environment variables:

```bash
# Override database URL
DATABASE_URL=postgresql://user:pass@host:5432/db make dev-no-db

# Verbose output
python devServer.py -v
```

## Performance Tips

### 1. Use Test Watch Mode for TDD

```bash
make test-watch
```

Tests run only on relevant file changes, saving time.

### 2. Separate Concerns

For very large projects, you can run services separately:

```bash
# Terminal 1
make db-up

# Terminal 2
make run

# Terminal 3
make test-watch
```

### 3. SQLite for Local Development

Use SQLite for quick iterations:

```bash
make dev-sqlite
```

Then test against PostgreSQL before deployment:

```bash
make dev
```

### 4. Skip Database for Frontend Work

If you're only working on request/response schemas:

```bash
make dev-no-db
```

(Assumes database already running or you're testing schema validation)

## Cleanup

### Stop Development Environment

```bash
# From the terminal running `make dev`, press Ctrl+C
# Automatically cleans up all processes and stops docker-compose
```

### Clean Build Artifacts

```bash
make clean
```

Removes:

- Python cache files (`__pycache__`)
- pytest cache (`.pytest_cache`)
- Type checking cache (`.mypy_cache`)
- Linter cache (`.ruff_cache`)
- Development database (`assets/dev_db.sqlite`)

## Integration with VS Code

### Debug Configuration

Three debug configurations available (see `.vscode/launch.json`):

1. **pytest** - Run all tests in current file with debugger
2. **pytest (current test)** - Run single test under cursor
3. **FastAPI server** - Debug the running server

### Using Debugger

```bash
# Start dev environment
make dev

# In VS Code: Press F5 → Select "FastAPI server"
# Server runs with debugger attached
# Set breakpoints and they'll work
```

### Debugging Tests

```bash
# In VS Code: Open a test file
# Press F5 → Select "pytest"
# Tests run with debugger attached
```

## CI/CD Considerations

### In GitHub Actions

```yaml
- name: Install dependencies
  run: make install

- name: Run linter
  run: make lint

- name: Run tests
  run: make test
  env:
    DATABASE_URL: sqlite:///test.db
```

### Database for CI

CI pipelines typically use:

```bash
# Use SQLite in CI (no Docker required)
make test
```

Or use service containers:

```bash
# PostgreSQL in GitHub Actions
services:
  postgres:
    image: postgres:16-alpine
    env:
      POSTGRES_PASSWORD: postgres
```

## Production Deployment

For production, run the production server:

```bash
# Respects CPU count
make run-prod

# Custom worker count
WORKERS=8 uvicorn app.main:create_app --factory --host 0.0.0.0 --port 8000 --workers 8
```

Use a process manager like Supervisor or systemd in production.

## Troubleshooting Checklist

- [ ] Python 3.9+ installed? (`python --version`)
- [ ] Virtual environment activated? (`which python` shows venv path)
- [ ] Dependencies installed? (`make install`)
- [ ] Docker running? (`docker ps` works)
- [ ] Port 8000 available? (`lsof -i :8000`)
- [ ] Port 5432 available? (`lsof -i :5432`)
- [ ] `.env` file exists? (`ls .env`)
- [ ] DATABASE_URL set? (`grep DATABASE_URL .env`)

## Advanced Usage

### Custom Database URL

```bash
DATABASE_URL="postgresql://user:pass@remote-host:5432/db" make dev-no-db
```

### Multiple Concurrent Dev Environments

```bash
# Terminal 1: Feature A with SQLite
make dev-sqlite

# Terminal 2: Feature B (different port, if configured)
# Requires app/config.py update for PORT setting
```

### Extending the Dev Server

To add more processes, edit `devServer.py`:

```python
def _get_commands(self) -> List[Command]:
    commands = []

    # ... existing commands ...

    # Add your custom command
    commands.append(
        Command(
            command="your-custom-command here",
            name="custom-service",
            prefix_color="yellow",
            description="What this does"
        )
    )

    return commands
```

Then run: `python devServer.py`

## Quick Reference

```bash
# Start everything
make dev

# Just the server (database already running)
make run

# Just the tests
make test-watch

# Stop everything
# Press Ctrl+C in the terminal

# Clean up
make clean

# Format and lint
make format
make lint

# Production run
make run-prod
```

---

For issues or questions, check that:

1. You're in the correct virtual environment
2. All dependencies are installed (`make install`)
3. Python version is 3.9+ (`python --version`)
4. You have Docker Desktop installed (for PostgreSQL)
