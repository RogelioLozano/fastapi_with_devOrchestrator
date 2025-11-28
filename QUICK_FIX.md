# Quick Fix for Docker Certificate Error

## TL;DR

If you see: `x509: certificate signed by unknown authority`

**Just run:** `make dev`

The dev server will automatically:

1. Detect the certificate error
2. Fall back to SQLite
3. Continue normally with full functionality ✓

## One-Step Solutions

### Automatic Fallback (Best)

```bash
make dev
# Dev server handles the error automatically
# Uses SQLite, full development experience
```

### Explicit SQLite Mode

```bash
make dev-sqlite
# Skip Docker entirely, use SQLite
# Faster startup, no certificate issues
```

### Verbose Mode (Debugging)

```bash
python devServer.py -v
# See detailed output about what's happening
```

## What Happens

```
$ make dev
  ↓
PostgreSQL attempt
  ↓
Certificate error? → Dev server detects it
  ↓
Automatic SQLite fallback
  ↓
FastAPI starts → Tests start → Docs start
  ↓
Full development! ✓
```

## Development Works Perfectly

With SQLite you get:

- ✅ Auto-reload on code changes
- ✅ Auto-run tests
- ✅ Interactive API docs
- ✅ Full development experience
- ✅ No Docker issues

## Need PostgreSQL Later?

When you need to test PostgreSQL specifically:

1. Fix your Docker certificate issue (consult Docker docs)
2. Run: `make dev` (will use PostgreSQL when Docker works)
3. Or continue with SQLite (perfectly fine for development)

## Bottom Line

**You can develop normally right now.** The certificate error is a Docker system issue, not a problem with your code. SQLite provides everything you need for development.

---

For more details, see: `DOCKER_CERTIFICATE_FIX.md`
