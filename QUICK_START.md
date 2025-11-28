# 🚀 Quick Start Guide - Python Dev Server

## One Command to Rule Them All

```bash
make dev
```

That's it! This single command:

1. **Starts PostgreSQL** (via Docker) 🐘
2. **Starts FastAPI** server with auto-reload 🔄
3. **Starts test watcher** (auto-runs tests) ✓
4. **Starts docs server** (if you have docs/) 📚

## What You'll See

```
[main:14:30:20] Starting development environment...
[database:14:30:20] Starting PostgreSQL via docker-compose...
[database:14:30:25] Database is ready! ✓
[FastAPI:14:30:27] Uvicorn running on http://0.0.0.0:8000
[pytest-watch:14:30:28] Watching for changes...
[main:14:30:30] All processes started! Press Ctrl+C to stop
[main:14:30:30] FastAPI: http://localhost:8000
[main:14:30:30] API Docs: http://localhost:8000/docs
```

## Then What?

### Option A: Use Interactive API Docs

```bash
# Open in browser
open http://localhost:8000/docs

# Try your endpoints
# Changes auto-reload ✨
```

### Option B: Test Your API

```bash
# In another terminal
curl http://localhost:8000/health

# Your tests auto-run when you change code
```

## Stop Everything

```bash
# In the dev server terminal
Press Ctrl+C

# Everything shuts down gracefully ✓
# PostgreSQL container stops automatically
```

## If You Don't Have Docker

```bash
make dev-sqlite
```

Uses SQLite instead (same functionality, no Docker needed).

## What If You Want Just One Thing?

| I want...         | Command           |
| ----------------- | ----------------- |
| Just the database | `make db-up`      |
| Just the server   | `make run`        |
| Just the tests    | `make test`       |
| Auto-rerun tests  | `make test-watch` |
| Clean everything  | `make clean`      |

## Development Loop

```
1. make dev                    ← Start everything once
2. Edit code
   → FastAPI reloads automatically ✨
   → Tests run automatically ✨
3. View results in terminal
4. Repeat steps 2-3
5. Ctrl+C when done
```

## Debugging

### See More Details

```bash
python devServer.py -v         # Verbose mode
```

### Check If Tests Are Running

Look for lines like:

```
[pytest-watch:14:30:40] tests/test_items.py::test_create_item PASSED
```

### Check If Server Reloaded

Look for lines like:

```
[FastAPI:14:30:50] Uvicorn reloading...
[FastAPI:14:30:51] Uvicorn running on http://0.0.0.0:8000
```

## Common Scenarios

### Scenario 1: Adding a New Endpoint

1. `make dev` starts everything
2. Edit `app/api/v1/items.py`
3. Server reloads automatically ✓
4. Test it in browser at `http://localhost:8000/docs`

### Scenario 2: Fixing a Bug

1. Server already running from `make dev`
2. Edit code
3. Server reloads ✓
4. See your fix immediately

### Scenario 3: Writing Tests

1. `make dev` already running
2. Create/edit test file in `tests/`
3. Tests run automatically ✓
4. See results in terminal

### Scenario 4: Adding a Package

1. `pip install new-package`
2. Keep dev server running
3. Import in code
4. Server auto-reloads with new import

### Scenario 5: Checking Database

1. Dev server running with PostgreSQL
2. Connect separately:
   ```bash
   docker exec -it technical_challenge_postgres psql -U postgres
   ```
3. Query your data
4. Exit psql (`\q`)

## Performance Tips

### For First Time Running

```bash
# Takes ~5-10 seconds while Docker starts
make dev
# Wait for "Database is ready! ✓" message
```

### For Quick Iterations

```bash
# Faster startup (no Docker)
make dev-sqlite
# Starts in ~3 seconds
```

### For Long Sessions

```bash
# Keep dev server running
make dev

# Do all your work
# Auto-reload is your friend

# Stop when done
Ctrl+C
```

## Troubleshooting Quick Fixes

| Problem                  | Fix                                                        |
| ------------------------ | ---------------------------------------------------------- |
| Port 8000 in use         | `lsof -ti:8000 \| xargs kill -9` then `make dev`           |
| Port 5432 in use         | `make db-down` then `make dev`                             |
| Docker certificate error | Use `make dev-sqlite` (automatic fallback also works)      |
| Docker not installed     | `make dev-sqlite` instead                                  |
| Tests not running        | Check `pytest-watch` installed: `pip install pytest-watch` |
| Database not ready       | Wait 30 seconds, or restart: `make db-down && make dev`    |

**Note:** If you see "x509: certificate signed by unknown authority" error, the dev server automatically falls back to SQLite. This is a Docker system configuration issue, not a problem with your code. SQLite works perfectly for development!

## Documentation

For detailed info, see:

- **`DEV_WORKFLOW.md`** - Complete guide with all options
- **`DEV_SERVER_COMPARISON.md`** - How Python vs Node.js approach works
- **`IMPLEMENTATION_SUMMARY.md`** - Technical details

## TL;DR

```bash
# Start development
make dev

# Make changes, watch them auto-reload
# Tests run automatically

# Stop
Ctrl+C

# Done! 🎉
```

---

**That's it!** You have a professional development setup that rivals the Node.js experience. Happy coding! 🚀
