"""Where agent-written code runs.

ProjectEnvironment implements ADK's BaseEnvironment with a minimal
child-process environment to reduce exposure of environment secrets.

Supports both Windows and Linux.

The source screen is a tripwire for obvious mistakes, not a sandbox.
"""

from __future__ import annotations
import shlex
import subprocess
import asyncio
import contextlib
import os
import re
import signal
import sys
from pathlib import Path

from google.adk.environment import BaseEnvironment, ExecutionResult

from app.harness.project import LAKE


BLOCKED = {
    "network access": r"\b(import|from)\s+(socket|requests|urllib|http|httpx|aiohttp|ftplib|smtplib)\b",
    "starting processes": r"\b(import|from)\s+(subprocess|multiprocessing)\b|os\.(system|popen|exec|spawn|fork)",
    "dynamic code": r"\b(eval|exec|compile|__import__)\s*\(",
    "deleting folders": r"shutil\.rmtree",
}

def python_command(*args: str) -> str:
    """Build a Python command for the current operating system."""

    command = [sys.executable, *args]

    if os.name == "nt":
        return subprocess.list2cmdline(command)

    return shlex.join(command)


def cpus() -> int:
    """Return the number of CPUs available to this process."""

    if os.name != "nt":
        with contextlib.suppress(OSError, ValueError):
            quota, period = (
                Path("/sys/fs/cgroup/cpu.max")
                .read_text()
                .split()[:2]
            )

            if quota != "max":
                return max(1, int(int(quota) / int(period)))

    affinity = getattr(os, "sched_getaffinity", None)

    return len(affinity(0)) if affinity else os.cpu_count() or 1


def screen(source: str) -> list[str]:
    """Names of blocked behaviours found in a script's source."""

    return [
        name
        for name, pattern in BLOCKED.items()
        if re.search(pattern, source)
    ]


class ProjectEnvironment(BaseEnvironment):
    """Runs commands in one folder with a minimal environment."""

    def __init__(
        self,
        working_dir: Path,
        extra_env: dict[str, str] | None = None,
    ):
        super().__init__()

        self._working_dir = working_dir.resolve()
        self._extra_env = extra_env or {}

    @property
    def working_dir(self) -> Path:
        return self._working_dir

    async def initialize(self) -> None:
        (self._working_dir / ".home").mkdir(
            parents=True,
            exist_ok=True,
        )

        self.is_initialized = True

    async def execute(
        self,
        command: str,
        *,
        timeout: float | None = None,
    ) -> ExecutionResult:

        if not self.is_initialized:
            await self.initialize()

        # POSIX process-group isolation is not available
        # in the same form on Windows.
        process_options = {}

        if os.name != "nt":
            process_options["start_new_session"] = True

        process = await asyncio.create_subprocess_shell(
            command,
            cwd=self._working_dir,
            env=self._child_env(),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            **process_options,
        )

        try:
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout,
            )

            timed_out = False

        except TimeoutError:
            _kill(process)

            stdout, stderr = await process.communicate()

            timed_out = True

        except asyncio.CancelledError:
            _kill(process)
            raise

        return ExecutionResult(
            exit_code=(
                -1
                if timed_out or process.returncode is None
                else process.returncode
            ),
            stdout=stdout.decode(errors="replace"),
            stderr=stderr.decode(errors="replace"),
            timed_out=timed_out,
        )

    async def read_file(self, path: Path) -> bytes:
        return (self._working_dir / path).read_bytes()

    async def write_file(
        self,
        path: Path,
        content: str | bytes,
    ) -> None:

        target = self._working_dir / path

        target.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        target.write_bytes(
            content.encode()
            if isinstance(content, str)
            else content
        )

    def _child_env(self) -> dict[str, str]:
        """Construct a minimal platform-compatible environment."""

        python_dir = str(Path(sys.executable).parent)
        home_dir = str(self._working_dir / ".home")

        if os.name == "nt":

            system_root = os.environ.get(
                "SystemRoot",
                r"C:\Windows",
            )

            path = os.pathsep.join([
                python_dir,
                str(Path(system_root) / "System32"),
                system_root,
            ])

            # Only inherit selected Windows system variables.
            platform_env = {
                key: os.environ[key]
                for key in (
                    "SystemRoot",
                    "WINDIR",
                    "COMSPEC",
                    "PATHEXT",
                    "TEMP",
                    "TMP",
                )
                if key in os.environ
            }

            platform_env["USERPROFILE"] = home_dir

        else:

            path = os.pathsep.join([
                python_dir,
                "/usr/bin",
                "/bin",
            ])

            platform_env = {}

        return {
            **platform_env,
            "PATH": path,
            "HOME": home_dir,
            "DATA_DIR": str(LAKE),
            "PYTHONHASHSEED": "0",
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONIOENCODING": "utf-8",
            "MPLBACKEND": "Agg",
            "OMP_NUM_THREADS": str(cpus()),
            "PYTHONPATH": str(self._working_dir),
            "LANG": "C.UTF-8",
            **self._extra_env,
        }


def _kill(process: asyncio.subprocess.Process) -> None:
    """Terminate a process using platform-compatible methods."""

    if process.returncode is not None:
        return

    if os.name == "nt":

        with contextlib.suppress(ProcessLookupError):
            process.kill()

    else:

        try:
            os.killpg(process.pid, signal.SIGKILL)

        except (ProcessLookupError, PermissionError):

            if process.returncode is None:
                process.kill()