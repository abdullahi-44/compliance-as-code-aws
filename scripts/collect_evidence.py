#!/usr/bin/env python3

import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path


def run_command(command):
    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=False,
    )

    return {
        "command": " ".join(command),
        "exit_code": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
    }


def main():
    evidence_directory = Path("evidence")
    evidence_directory.mkdir(exist_ok=True)

    evidence = {
        "collected_at": datetime.now(timezone.utc).isoformat(),
        "repository": os.getenv("GITHUB_REPOSITORY", "local"),
        "commit": os.getenv("GITHUB_SHA", "local"),
        "workflow": os.getenv("GITHUB_WORKFLOW", "local"),
        "run_id": os.getenv("GITHUB_RUN_ID", "local"),
        "terraform_validate": run_command(
            ["terraform", "-chdir=infra", "validate"]
        ),
        "exception_validation": run_command(
            ["python3", "scripts/check_exceptions.py"]
        ),
        "opa_policy": run_command(
            ["python3", "scripts/run_policy.py"]
        ),
    }

    output_file = evidence_directory / "compliance-result.json"

    with output_file.open("w") as file:
        json.dump(evidence, file, indent=2)

    print(f"Evidence written to {output_file}")


if __name__ == "__main__":
    main()