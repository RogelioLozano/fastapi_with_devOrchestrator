# Python Dev Server vs Node.js `concurrently`

This document compares the Node.js `devServer.js` (using `concurrently`) with the Python equivalent (`devServer.py`).

## Architecture Comparison

### Node.js Implementation (Your Original)

```javascript
// Uses the 'concurrently' npm package
const { result, commands } = concurrently(input, {
  killOthers: ["failure"], // Kill all on any failure
  cwd: path.resolve(__dirname),
  prefix: "[{name}:{pid}]", // Format: [serviceName:processId]
  restartDelay: 3000, // Wait 3s before restart
  restartTries: 3, // Retry 3 times on failure
});

// Signal handling
process.on("SIGINT", exitHandler); // Ctrl+C
process.on("SIGTERM", exitHandler);
process.on("SIGHUP", exitHandler);

// File watching for hot reload
chokidar.watch(".", { ignored, ignoreInitial: true }).on(
  "all",
  debounce((_, changedPath) => {
    // Auto-restart processes based on file changes
  }, 200)
);
```

### Python Implementation (`devServer.py`)

```python
# Uses Python's subprocess module with concurrent execution
class DevServerOrchestrator:
    def __init__(self, no_db: bool = False, use_sqlite: bool = False):
        self.processes: List[subprocess.Popen] = []
        self.commands: Dict[str, subprocess.Popen] = {}

        # Register signal handlers
        for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
            signal.signal(sig, self._signal_handler)
        atexit.register(self._cleanup)

    def _execute_command(self, cmd: Command, shell: bool = False):
        """Execute command and stream output in real-time"""
        process = subprocess.Popen(
            cmd.command,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
            bufsize=1
        )

        # Stream output with threading
        def stream_output():
            for line in iter(process.stdout.readline, ''):
                self._log(cmd.name, line.rstrip(), cmd.prefix_color)

        thread = threading.Thread(target=stream_output, daemon=True)
        thread.start()
```

## Feature Comparison

| Feature                | Node.js                      | Python                           |
| ---------------------- | ---------------------------- | -------------------------------- |
| **Process Management** | `concurrently` npm package   | `subprocess` + `threading`       |
| **Signal Handling**    | `process.on()` events        | `signal.signal()` + `atexit`     |
| **File Watching**      | `chokidar` library           | Manual, configurable per need    |
| **Auto-Restart**       | Built-in with `restartTries` | Via file watchers (uvicorn, ptw) |
| **Colored Output**     | ANSI colors built-in         | Custom ANSI color implementation |
| **Database Startup**   | Manual shell script          | Built-in Docker Compose handling |
| **Configuration**      | CLI args + env vars          | CLI args + env vars              |
| **Concurrency**        | Event-driven                 | Thread-based streaming           |

## Process Management Strategy

### Node.js Approach

- **Philosophy**: Declarative list of commands → run concurrently
- **Monitoring**: Watches all processes, kills others on failure
- **Restart**: Automatic with delay and retry limits
- **Cleanup**: Signal handlers call `stop.sh`

```javascript
const commands = [
  { command: "npm run docs:clean-dev", name: "docs" },
  { command: "./scripts/local/start.sh", name: "scaffold" },
  { command: samCmd, name: "SAM CLI" },
];
concurrently(commands, { killOthers: ["failure"] });
```

### Python Approach

- **Philosophy**: Orchestrator class with specialized methods
- **Monitoring**: Polls process status, auto-detects crashes
- **Restart**: Tools handle their own reloading (uvicorn `--reload`, ptw watch)
- **Cleanup**: `atexit` and signal handlers call `docker-compose down`

```python
def _get_commands(self) -> List[Command]:
    return [
        Command(command='...', name='FastAPI', prefix_color='green'),
        Command(command='...', name='pytest-watch', prefix_color='blue'),
    ]

for cmd in self._get_commands():
    self._execute_command(cmd, shell=True)
```

## Key Differences

### 1. Database Initialization

**Node.js:**

- Delegates to shell script (`./scripts/local/start.sh`)
- Script handles Docker, migrations, setup
- Blocking call, waits for completion

**Python:**

- Built-in Docker Compose handling
- Intelligent fallback to SQLite if Docker unavailable
- Waits for database readiness with timeout and retries

### 2. Auto-Restart Logic

**Node.js:**

- `concurrently` handles restart with delay
- Can restart on failure or manual trigger

**Python:**

- Uvicorn handles its own restart (`--reload` flag)
- pytest-watch handles test re-runs (`ptw`)
- No central restart coordinator needed

### 3. Signal Handling

**Node.js:**

```javascript
process.on("SIGINT", exitHandler); // Ctrl+C
process.on("SIGTERM", exitHandler); // System shutdown
```

**Python:**

```python
for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
    signal.signal(sig, self._signal_handler)
```

### 4. File Watching

**Node.js:**

- Watches ALL files with `chokidar`
- Debounced (200ms)
- Conditional restart based on file type

```javascript
chokidar.watch(".", { ignored, ignoreInitial: true }).on(
  "all",
  debounce((_, changedPath) => {
    if (changedPath.endsWith("template.yml")) {
      restartProcess(lambdaProcess);
    }
  }, 200)
);
```

**Python:**

- Each tool watches its own files
- Uvicorn watches Python files (built-in)
- pytest-watch watches test files (built-in)
- No centralized file watcher needed

## Process Hierarchy

### Node.js

```
devServer.js
├─ docs build process (npm)
├─ watcher (node ./watch.js)
├─ scaffold (./scripts/local/start.sh)
│  └─ docker-compose up -d
│  └─ migrations
│  └─ LocalStack setup
├─ SAM CLI (AWS Lambda emulator)
├─ SAM LOCAL (Lambda runtime)
├─ UI (Vite dev server)
└─ Magic (Auth UI)
```

### Python

```
devServer.py
├─ PostgreSQL (docker-compose)
│  └─ Auto-detect readiness
│  └─ Fallback to SQLite
├─ FastAPI (uvicorn --reload)
│  └─ Auto-reload on code changes
├─ pytest-watch (ptw)
│  └─ Auto-run on test/code changes
└─ Documentation Server (http.server)
   └─ Serve static docs
```

## Docker/Container Handling

### Node.js

- Relies on shell script to manage Docker
- Manual container setup in `start.sh`
- Error handling in shell

### Python

- Integrated Docker Compose management
- Automatic readiness checks
- Graceful fallback to SQLite
- Built-in cleanup on exit

```python
# Automatic database readiness check
def _wait_for_database(self, timeout: int = 30) -> bool:
    """Wait for database to be ready"""
    while time.time() - start_time < timeout:
        try:
            engine = create_engine(db_url, pool_pre_ping=True)
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return True
        except Exception:
            time.sleep(2)
    return False
```

## Output Formatting

### Node.js

```
[docs:12345] npm run docs:clean-dev output
[watcher:12346] File changed: src/handlers.ts
[scaffold:12347] Creating KMS keys...
[SAM CLI:12348] Loaded serverless app, Listening on 127.0.0.1:3000
[ui:12349] ✓ built in 234ms
```

### Python

```
[docs:14:30:22] Documentation server started on :8001
[FastAPI:14:30:23] Uvicorn running on http://127.0.0.1:8000
[pytest-watch:14:30:24] Watching for changes...
[database:14:30:25] Database is ready! ✓
[main:14:30:26] All processes started! Press Ctrl+C to stop
```

## Configuration Methods

Both support similar configuration approaches:

### Node.js

```bash
# CLI flags
npm run dev -- -r              # Remote config
npm run dev -- -d              # Debug mode
npm run dev -- --no-open       # Don't open browser

# Environment variables
SNOWFLAKE_LOCAL_SCHEMA=CUSTOM npm run dev
USE_LOCALSTACK=true npm run dev
```

### Python

```bash
# CLI flags
make dev                       # Full environment
make dev-sqlite                # SQLite only
make dev-no-db                 # Skip database
python devServer.py --verbose  # Verbose mode

# Environment variables
DATABASE_URL=postgresql://... make dev-no-db
WORKERS=8 make run-prod
```

## Advantages of Each Approach

### Node.js (`concurrently`)

✅ Declarative process list  
✅ Built-in restart with configurable delays  
✅ File watching with debounce  
✅ Central coordination of all processes  
✅ Process interdependency management

### Python (`devServer.py`)

✅ No external npm package dependency  
✅ Integrated database handling  
✅ Automatic Docker/SQLite fallback  
✅ Better Python ecosystem integration  
✅ Simpler for Python-only projects  
✅ Direct subprocess control  
✅ Type hints and IDE support

## When to Use Each

### Use Node.js `concurrently` When:

- Managing mixed language services (Node + Go + Python, etc.)
- Need complex inter-process coordination
- Project is already Node.js-based
- Need sophisticated file watching logic
- Require custom restart policies

### Use Python `devServer.py` When:

- Pure Python project (like this FastAPI app)
- Want to avoid npm dependencies
- Need database auto-detection
- Want integrated Docker handling
- Prefer Python maintainability for team

## Migration Path (If Needed)

If you wanted to switch from Python back to Node.js:

```javascript
// npm install concurrently chokidar lodash
const { concurrently } = require("concurrently");

const commands = [
  {
    command: "docker-compose up -d",
    name: "database",
    prefixColor: "cyan",
  },
  {
    command:
      "uvicorn app.main:create_app --factory --reload --host 0.0.0.0 --port 8000",
    name: "FastAPI",
    prefixColor: "green",
  },
  {
    command: "ptw --runner pytest -v",
    name: "pytest-watch",
    prefixColor: "blue",
  },
];

concurrently(commands, {
  killOthers: ["failure"],
  prefix: "[{name}:{pid}]",
  restartDelay: 3000,
});
```

## Performance Considerations

| Aspect               | Node.js                 | Python                        |
| -------------------- | ----------------------- | ----------------------------- |
| **Startup Time**     | ~1-2s                   | ~2-3s (Python startup)        |
| **Memory Usage**     | Lower (Node event loop) | Moderate (Python threads)     |
| **Process Overhead** | Minimal                 | Minimal (similar subprocess)  |
| **Restart Speed**    | Configurable delays     | Fast (tools handle their own) |
| **CPU Usage**        | Lower (async/await)     | Similar (not CPU-bound)       |

Both are suitable for development. Python's startup cost is negligible for a dev server.

## Extensibility

### Adding a New Process

**Node.js:**

```javascript
commands.push({
  command: "my-service --port 9000",
  name: "my-service",
  prefixColor: "yellow",
});
```

**Python:**

```python
def _get_commands(self) -> List[Command]:
    commands = [...]  # existing
    commands.append(
        Command(
            command='my-service --port 9000',
            name='my-service',
            prefix_color='yellow',
            description='My custom service'
        )
    )
    return commands
```

Both are equally simple to extend.

## Conclusion

The Python `devServer.py` is a feature-complete equivalent of Node.js `concurrently` specifically tailored for FastAPI/Python development:

- **Reduces Dependencies**: No npm package needed
- **Better Integration**: Docker/database handling built-in
- **Maintainability**: Pure Python, familiar to Python developers
- **Functionality**: All critical features present (process management, signal handling, output formatting)
- **Flexibility**: Easy to customize for Python-specific needs

For a pure Python project, the Python approach is cleaner and more maintainable. For mixed-language projects, Node.js's `concurrently` remains the better choice.
