import asyncio
from pathlib import Path

from app.harness.environment import (
    ProjectEnvironment,
    python_command,
)


async def main():

    root = Path("runs/analysis").resolve()

    env = ProjectEnvironment(root)

    await env.initialize()

    script = root / "scripts" / "approved_count.py"

    print("Working directory:", env.working_dir)
    print("Script exists:", script.is_file())

    if not script.is_file():
        print("Error: Analyst script not found.")
        return

    command = python_command("scripts/approved_count.py")

    print("Command:", command)

    result = await env.execute(
        command,
        timeout=30,
    )

    print("Exit code:", result.exit_code)
    print("Output:", result.stdout)
    print("Errors:", result.stderr)
    print("Timed out:", result.timed_out)


if __name__ == "__main__":
    asyncio.run(main())