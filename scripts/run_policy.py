#!/usr/bin/env python3

import json
import subprocess
import sys
from datetime import date
from pathlib import Path


PLAN_FILE = Path("tfplan.json")
EXCEPTIONS_FILE = Path("exceptions/exceptions.json")
INPUT_FILE = Path("policy-input.json")


def main():
    if not PLAN_FILE.exists():
        print(f"ERROR: {PLAN_FILE} was not found", flush=True)
        sys.exit(1)

    if not EXCEPTIONS_FILE.exists():
        print(f"ERROR: {EXCEPTIONS_FILE} was not found", flush=True)
        sys.exit(1)

    with PLAN_FILE.open() as file:
        plan = json.load(file)

    with EXCEPTIONS_FILE.open() as file:
        exceptions = json.load(file)

    plan["exceptions"] = exceptions
    plan["current_date"] = date.today().isoformat()

    with INPUT_FILE.open("w") as file:
        json.dump(plan, file, indent=2)

    result = subprocess.run(
        [
            "opa",
            "eval",
            "--format",
            "json",
            "--data",
            "policy/policy.rego",
            "--input",
            str(INPUT_FILE),
            "data.terraform.compliance.violations",
        ],
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        print("ERROR: OPA evaluation failed", flush=True)
        print(result.stderr, flush=True)
        sys.exit(result.returncode)

    try:
        output = json.loads(result.stdout)
        violations = output["result"][0]["expressions"][0]["value"]
    except (KeyError, IndexError, json.JSONDecodeError) as error:
        print("ERROR: Could not read OPA output", flush=True)
        print(f"Details: {error}", flush=True)
        print("Raw OPA output:", flush=True)
        print(result.stdout, flush=True)
        sys.exit(1)

    if not violations:
        print("Compliance policy passed.", flush=True)
        return

    print("Compliance policy failed:", flush=True)

    for violation in violations:
        print(
            f"- [{violation['rule_id']}] "
            f"{violation['resource']}: "
            f"{violation['message']} "
            f"({violation['control']})",
            flush=True,
        )

    sys.exit(1)


if __name__ == "__main__":
    main()

