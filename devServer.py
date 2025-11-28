#!/usr/bin/env python3
"""
Development server orchestrator for FastAPI application.

Manages multiple concurrent processes:
- PostgreSQL database (via Docker)
- FastAPI server with auto-reload
- Tests watcher for auto-rerun
- Optional documentation server

Similar to Node.js concurrently, but for Python.
"""

import subprocess
import signal
import sys
import time
import argparse
import atexit
from pathlib import Path
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Command:
    """Represents a concurrent process to run."""
    command: str
    name: str
    prefix_color: str = "white"
    description: str = ""


class DevServerOrchestrator:
    """Orchestrates multiple concurrent development processes."""

    # ANSI color codes
    COLORS = {
        "red": "\033[91m",
        "green": "\033[92m",
        "yellow": "\033[93m",
        "blue": "\033[94m",
        "magenta": "\033[95m",
        "cyan": "\033[96m",
        "white": "\033[97m",
        "reset": "\033[0m",
        "bold": "\033[1m",
    }

    def __init__(self, no_db: bool = False, use_sqlite: bool = False, verbose: bool = False):
        """
        Initialize the orchestrator.

        Args:
            no_db: Skip database startup
            use_sqlite: Use SQLite instead of PostgreSQL
            verbose: Enable verbose output
        """
        self.no_db = no_db
        self.use_sqlite = use_sqlite
        self.verbose = verbose
        self.processes: List[subprocess.Popen] = []
        self.commands: Dict[str, subprocess.Popen] = {}
        self.start_time = datetime.now()

        # Register signal handlers for graceful shutdown
        for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
            signal.signal(sig, self._signal_handler)
        atexit.register(self._cleanup)

    def _signal_handler(self, signum, frame):
        """Handle termination signals gracefully."""
        sig_name = signal.Signals(signum).name
        self._log("main", f"Received {sig_name}, shutting down...", "yellow")
        self._cleanup()
        sys.exit(0)

    def _log(self, process_name: str, message: str, color: str = "white"):
        """Log a message with process name and timestamp."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        color_code = self.COLORS.get(color, "")
        reset = self.COLORS["reset"]
        bold = self.COLORS["bold"]

        print(
            f"{color_code}{bold}[{process_name}:{timestamp}]{reset} {message}"
        )

    def _execute_command(
        self,
        cmd: Command,
        shell: bool = False
    ) -> subprocess.Popen:
        """
        Execute a command and return the process.

        Args:
            cmd: Command to execute
            shell: Whether to run in shell mode

        Returns:
            subprocess.Popen instance
        """
        try:
            self._log(cmd.name, f"Starting: {cmd.command}", cmd.prefix_color)

            # Parse command
            if shell:
                process = subprocess.Popen(
                    cmd.command,
                    shell=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    universal_newlines=True,
                    bufsize=1
                )
            else:
                parts = cmd.command.split()
                process = subprocess.Popen(
                    parts,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    universal_newlines=True,
                    bufsize=1
                )

            # Stream output in a thread-safe way
            def stream_output():
                try:
                    for line in iter(process.stdout.readline, ''):
                        if line:
                            self._log(cmd.name, line.rstrip(), cmd.prefix_color)
                except:
                    pass
                finally:
                    process.stdout.close()

            # Create daemon thread to stream output
            import threading
            thread = threading.Thread(target=stream_output, daemon=True)
            thread.start()

            self.processes.append(process)
            self.commands[cmd.name] = process

            return process

        except Exception as e:
            self._log(cmd.name, f"Failed to start: {e}", "red")
            raise

    def _check_docker_available(self) -> bool:
        """Check if Docker is available."""
        try:
            subprocess.run(
                ["docker", "--version"],
                capture_output=True,
                check=True,
                timeout=5
            )
            return True
        except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
            return False

    def _check_docker_compose_running(self) -> bool:
        """Check if docker-compose services are already running."""
        try:
            result = subprocess.run(
                ["docker-compose", "ps", "--services"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0 and len(result.stdout.strip()) > 0
        except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
            return False

    def _wait_for_database(self, timeout: int = 30) -> bool:
        """
        Wait for database to be ready.

        Args:
            timeout: Seconds to wait

        Returns:
            True if database is ready, False on timeout
        """
        import sqlite3
        from sqlalchemy import create_engine, text

        start_time = time.time()
        db_url = "sqlite:///assets/dev_db.sqlite"

        if not self.use_sqlite:
            db_url = "postgresql://postgres:postgres@localhost:5432/technical_challenge"

        self._log("database", "Waiting for database to be ready...", "cyan")

        while time.time() - start_time < timeout:
            try:
                if self.use_sqlite:
                    # For SQLite, just check file access
                    db_path = Path("assets/dev_db.sqlite")
                    if not db_path.parent.exists():
                        db_path.parent.mkdir(parents=True, exist_ok=True)
                else:
                    # For PostgreSQL, test connection
                    engine = create_engine(db_url, pool_pre_ping=True)
                    with engine.connect() as conn:
                        conn.execute(text("SELECT 1"))
                    engine.dispose()

                self._log("database", "Database is ready! ✓", "green")
                return True

            except Exception as e:
                if self.verbose:
                    self._log("database", f"Still waiting... ({str(e)[:50]})", "yellow")
                time.sleep(2)

        self._log("database", f"Database did not become ready within {timeout}s", "red")
        return False

    def start_database(self) -> bool:
        """Start database services."""
        if self.no_db:
            self._log("database", "Skipping database startup (--no-db)", "yellow")
            return True

        if self.use_sqlite:
            self._log("database", "Using SQLite (file-based)", "cyan")
            assets_dir = Path("assets")
            assets_dir.mkdir(exist_ok=True)
            return self._wait_for_database()

        # Start PostgreSQL via docker-compose
        if not self._check_docker_available():
            self._log("database", "Docker not available, using SQLite instead", "yellow")
            self.use_sqlite = True
            return self.start_database()

        if self._check_docker_compose_running():
            self._log("database", "docker-compose services already running", "cyan")
            return self._wait_for_database()

        self._log("database", "Starting PostgreSQL via docker-compose...", "cyan")

        try:
            # Start services
            result = subprocess.run(
                ["docker-compose", "up", "-d"],
                capture_output=True,
                text=True,
                timeout=60
            )

            if result.returncode != 0:
                error_msg = result.stderr.lower()
                # Handle certificate errors gracefully
                if "certificate" in error_msg or "x509" in error_msg:
                    self._log("database", "Docker certificate error detected", "yellow")
                    self._log("database", "This is a Docker/system configuration issue", "yellow")
                    self._log("database", "Falling back to SQLite for development", "yellow")
                else:
                    self._log("database", f"docker-compose up failed: {result.stderr[:100]}", "red")
                self.use_sqlite = True
                self._log("database", "Falling back to SQLite", "yellow")
                return self.start_database()

            self._log("database", "docker-compose services started", "green")
            return self._wait_for_database(timeout=30)

        except subprocess.TimeoutExpired:
            self._log("database", "docker-compose startup timed out (>60s)", "yellow")
            self._log("database", "Docker may be slow or unavailable", "yellow")
            self._log("database", "Falling back to SQLite", "yellow")
            self.use_sqlite = True
            return self.start_database()
        except Exception as e:
            self._log("database", f"Failed to start docker-compose: {e}", "red")
            self._log("database", "Falling back to SQLite", "yellow")
            self.use_sqlite = True
            return self.start_database()

    def _get_commands(self) -> List[Command]:
        """Get list of commands to run."""
        commands = []

        # FastAPI server with auto-reload
        db_url = "sqlite:///assets/dev_db.sqlite" if self.use_sqlite else \
                 "postgresql://postgres:postgres@localhost:5432/technical_challenge"

        env_vars = f"DATABASE_URL={db_url}"

        commands.append(
            Command(
                command=f"{env_vars} uvicorn app.main:create_app --factory --reload --host 0.0.0.0 --port 8000",
                name="FastAPI",
                prefix_color="green",
                description="FastAPI server with auto-reload"
            )
        )

        # Tests watcher
        commands.append(
            Command(
                command="ptw --runner pytest -v",
                name="pytest-watch",
                prefix_color="blue",
                description="Auto-run tests on file changes"
            )
        )

        # Optional: documentation server with mkdocs
        commands.append(
            Command(
                command="mkdocs serve --dev-addr 0.0.0.0:8001",
                name="docs",
                prefix_color="magenta",
                description="MkDocs documentation server"
            )
        )

        return commands

    def run(self):
        """Start all processes concurrently."""
        try:
            self._log("main", "Starting development environment...", "bold")
            self._log("main", f"Verbose mode: {self.verbose}", "white")
            self._log("main", f"Use SQLite: {self.use_sqlite}", "white")
            self._log("main", f"Skip database: {self.no_db}", "white")

            # Start database first
            if not self.start_database():
                self._log("main", "Failed to start database, exiting", "red")
                return False

            # Get and start commands
            commands = self._get_commands()

            for cmd in commands:
                if cmd.description:
                    self._log(cmd.name, cmd.description, "white")
                self._execute_command(cmd, shell=True)
                time.sleep(0.5)  # Stagger startup

            self._log("main", "All processes started! Press Ctrl+C to stop", "green")
            self._log("main", f"FastAPI: http://localhost:8000", "green")
            self._log("main", f"API Docs: http://localhost:8000/docs", "green")
            self._log("main", f"MkDocs: http://localhost:8001", "green")
            self._log("main", f"Database: {'SQLite (assets/dev_db.sqlite)' if self.use_sqlite else 'PostgreSQL'}", "green")

            # Wait for all processes
            while True:
                # Check if any process died unexpectedly
                for name, process in list(self.commands.items()):
                    if process.poll() is not None:
                        self._log(name, "Process exited unexpectedly", "red")
                time.sleep(1)

        except KeyboardInterrupt:
            self._log("main", "Interrupted", "yellow")
        except Exception as e:
            self._log("main", f"Error: {e}", "red")
            raise

    def _cleanup(self):
        """Clean up: stop all processes and Docker if needed."""
        self._log("main", "Cleaning up processes...", "yellow")

        # Kill all processes
        for process in reversed(self.processes):
            try:
                if process.poll() is None:  # Still running
                    process.terminate()
                    process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
            except:
                pass

        # Stop docker-compose if we started it
        if not self.no_db and not self.use_sqlite:
            try:
                self._log("main", "Stopping docker-compose...", "yellow")
                subprocess.run(
                    ["docker-compose", "down"],
                    capture_output=True,
                    timeout=30
                )
                self._log("main", "docker-compose stopped", "green")
            except:
                pass

        uptime = datetime.now() - self.start_time
        self._log("main", f"Development environment stopped (uptime: {uptime})", "yellow")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Development server orchestrator for FastAPI application"
    )
    parser.add_argument(
        "--no-db",
        action="store_true",
        help="Skip database startup"
    )
    parser.add_argument(
        "--sqlite",
        action="store_true",
        help="Use SQLite instead of PostgreSQL"
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose output"
    )

    args = parser.parse_args()

    orchestrator = DevServerOrchestrator(
        no_db=args.no_db,
        use_sqlite=args.sqlite,
        verbose=args.verbose
    )

    orchestrator.run()


if __name__ == "__main__":
    main()
