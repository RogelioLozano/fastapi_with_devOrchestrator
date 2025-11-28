# FastAPI Documentation

Welcome to the FastAPI Application documentation. This is a modern, production-ready FastAPI application with comprehensive development tooling and best practices.

## Features

- ✨ **FastAPI with Uvicorn** - Modern async web framework with automatic API documentation
- 🔧 **Pydantic v2** - Type-safe data validation with great IDE support
- 🐳 **PostgreSQL/SQLite** - PostgreSQL via Docker or SQLite for local development
- 🧪 **pytest** - Comprehensive testing with auto-watch capability
- 🎨 **Code Formatting** - Black and isort for consistent code style
- 🔍 **Linting** - Ruff and mypy for code quality and type checking
- ⚙️ **Dev Orchestrator** - Manage multiple concurrent processes with a single command
- 🔐 **CORS Middleware** - Support for cross-origin requests

## Quick Start

Start the entire development environment with a single command:

```bash
make dev
```

This orchestrates:

- **PostgreSQL database** (via Docker Compose)
- **FastAPI server** with auto-reload
- **Test watcher** that auto-runs tests on file changes
- **MkDocs server** for viewing this documentation

The API will be available at **http://localhost:8000**

### No Docker?

Use SQLite instead:

```bash
make dev-sqlite
```

## Tech Stack

| Component | Version |
| --------- | ------- |
| FastAPI   | 0.122.0 |
| Uvicorn   | 0.38.0  |
| Pydantic  | 2.12.5  |
| pytest    | 8.4.2   |
| ruff      | 0.14.6  |
| mypy      | 1.18.2  |
| black     | 25.11.0 |
| isort     | 6.1.0   |

## Next Steps

- [Getting Started](getting-started.md) - Installation and setup guide
- [API Reference](api-reference.md) - Complete API endpoint documentation
- [Development Guide](development.md) - Development workflow and debugging

## Documentation Sections

### [Getting Started](getting-started.md)

- Installation steps
- Running the application
- First API request
- Common commands

### [API Reference](api-reference.md)

- Root endpoints
- Items API (CRUD operations)
- Error responses
- Example usage with curl

### [Development](development.md)

- Development environment setup
- Test-driven development workflow
- Code quality tools
- Debugging techniques
- Adding new endpoints

## Project Structure

```
.
├── app/                      # Main application
│   ├── main.py              # App factory
│   ├── config.py            # Settings
│   ├── database.py          # Database setup
│   ├── models/              # SQLAlchemy models
│   ├── schemas/             # Pydantic schemas
│   ├── handlers/            # Request handlers
│   └── api/v1/              # API routes
├── tests/                   # Test suite
├── docs/                    # This documentation (MkDocs)
├── devServer.py             # Dev orchestrator
├── mkdocs.yml              # MkDocs configuration
├── docker-compose.yml      # PostgreSQL setup
├── Makefile                # Development commands
└── requirements.txt        # Dependencies
```

## Live API Documentation

When the FastAPI server is running, you can access:

- **Swagger UI** (Interactive): http://localhost:8000/docs
- **ReDoc** (Reference): http://localhost:8000/redoc

## Support

For common issues and troubleshooting, see the [Development Guide](development.md#troubleshooting).

---

**Last Updated**: November 2025
