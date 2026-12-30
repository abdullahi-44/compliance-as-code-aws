#!/usr/bin/env python3

import json
import sys
from datetime import date
from pathlib import Path


EXCEPTIONS_FILE = Path("exceptions/exceptions.json")

REQUIRED_FIELDS = {
    "rule_id",
    "resource",
    "owner",
    "reason",
    "approved",
    "expires",
    "ticket",
}


def main():
    if not EXCEPTIONS_FILE.exists():
        print(
            f"ERROR: {EXCEPTIONS_FILE} does not exist",
            flush=True,
        )
        sys.exit(1)

    try:
        with EXCEPTIONS_FILE.open() as file:
            exceptions = json.load(file)
    except json.JSONDecodeError as error:
        print(
            f"ERROR: Invalid JSON in {EXCEPTIONS_FILE}: {error}",
            flush=True,
        )
        sys.exit(1)

    if not isinstance(exceptions, list):
        print(
            "ERROR: exceptions.json must contain a JSON list",
            flush=True,
        )
        sys.exit(1)

    today = date.today()
    errors = []

    for index, exception in enumerate(exceptions, start=1):
        missing = REQUIRED_FIELDS - exception.keys()

        if missing:
            errors.append(
                f"Exception {index} is missing: {sorted(missing)}"
            )
            continue

        try:
            expiry = date.fromisoformat(exception["expires"])
        except ValueError:
            errors.append(
                f"Exception {index} has invalid expiry date: "
                f"{exception['expires']}"
            )
            continue

        if not exception["owner"].strip():
            errors.append(f"Exception {index} has no owner")

        if not exception["reason"].strip():
            errors.append(f"Exception {index} has no reason")

        if not exception["ticket"].strip():
            errors.append(f"Exception {index} has no ticket")

        if exception["approved"] is not True:
            errors.append(
                f"Exception {index} is not approved"
            )

        if expiry < today:
            errors.append(
                "EXPIRED EXCEPTION: "
                f"{exception['rule_id']} on "
                f"{exception['resource']} expired on "
                f"{exception['expires']} "
                f"(owner: {exception['owner']}, "
                f"ticket: {exception['ticket']})"
            )

    if errors:
        print("Exception validation failed:", flush=True)

        for error in errors:
            print(f"- {error}", flush=True)

        sys.exit(1)

    print(
        f"Validated {len(exceptions)} exception(s) successfully "
        f"as of {today.isoformat()}.",
        flush=True,
    )


if __name__ == "__main__":
    main()