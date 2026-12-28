# Compliance as Code AWS Demo

This project demonstrates compliance as code for a small, fictional AWS
environment.

Terraform defines the infrastructure, Open Policy Agent (OPA) evaluates the
Terraform plan, and GitHub Actions runs the checks automatically during pull
requests.

The project demonstrates a complete exception lifecycle:

1. An insecure infrastructure change is blocked.
2. An approved exception temporarily allows a known risk.
3. The exception expires and the pipeline fails again.

---

## What job requirement this proves

This project demonstrates experience with:

- Terraform infrastructure as code
- Policy as code using Open Policy Agent
- Automated compliance validation in CI/CD
- GitHub Actions pull-request controls
- PCI DSS and SOC 2 control mapping
- Exception ownership and expiration
- Continuous compliance evidence collection
- Automated policy testing
- Secure change-review workflows

The pipeline evaluates Terraform plans before changes can be merged. It blocks
insecure changes and creates evidence from each workflow run.

---

## Project goals

The goals of this project are to show that:

- Security requirements can be written as executable policies.
- Infrastructure changes can be checked automatically.
- Pull requests can be blocked when policy requirements are not met.
- Exceptions can be documented instead of silently ignoring violations.
- Exceptions must have an owner, reason, approval, ticket, and expiration date.
- Expired exceptions cause the pipeline to fail again.
- Compliance evidence can be collected automatically from CI/CD.

---

## Architecture

```text
Terraform configuration
        |
        v
Terraform plan
        |
        v
Terraform plan JSON
        |
        v
OPA policy evaluation
        |
        +----------------------------+
        |                            |
        v                            v
Policy failure                 Compliance evidence
blocks pull request            uploaded as artifact
```

The main process is:

1. GitHub Actions checks out the repository.
2. Terraform validates the configuration.
3. Terraform creates a plan.
4. The plan is converted to JSON.
5. Exception metadata is validated.
6. OPA evaluates the plan against the compliance rules.
7. The workflow fails if a violation is found.
8. Evidence is collected and uploaded as an artifact.

---

## Technology stack

- Terraform
- Open Policy Agent
- Rego
- Python
- GitHub Actions
- AWS Terraform provider

This project does not require deploying infrastructure to AWS.

---

## Compliance rules

| Rule ID | Requirement | Compliance mapping |
|---|---|---|
| `S3_PUBLIC_ACCESS` | S3 public access must be blocked | PCI DSS 7.2 / SOC 2 CC6.1 |
| `S3_ENCRYPTION` | S3 buckets must use server-side encryption | PCI DSS 3.6 / SOC 2 CC6.1 |
| `SSH_OPEN_TO_WORLD` | SSH must not be open to `0.0.0.0/0` | PCI DSS 1.3 / SOC 2 CC6.6 |

These mappings are educational examples for this portfolio project. A
production compliance program should maintain an approved control catalog and
confirm mappings with the organization's compliance and legal teams.

---

## Repository structure

```text
.
├── .github/
│   └── workflows/
│       └── compliance.yml
├── infra/
│   ├── main.tf
│   ├── variables.tf
│   └── versions.tf
├── policy/
│   ├── policy.rego
│   └── policy_test.rego
├── exceptions/
│   └── exceptions.json
├── scripts/
│   ├── check_exceptions.py
│   ├── collect_evidence.py
│   └── run_policy.py
├── evidence/
├── docs/
│   ├── blocked-insecure-change.png
│   ├── approved-exception.png
│   └── expired-exception.png
├── .gitignore
└── README.md
```

---

## Infrastructure

The Terraform configuration contains:

- A fictional S3 bucket for application data.
- S3 public-access blocking.
- S3 server-side encryption.
- A fictional application security group.
- HTTPS access on port 443.
- A deliberately unsafe SSH rule for demonstrating policy enforcement.

The project uses fictional infrastructure values for policy testing. It is not
intended to deploy successfully to a real AWS account without additional
configuration.

---

## Prerequisites

Install the following tools:

- Git
- Terraform version 1.6 or newer
- Open Policy Agent
- Python 3

Check the installed versions:

```bash
git --version
terraform version
opa version
python3 --version
```

---

## Run the project locally

All commands below should be run from the repository root.

### Initialize Terraform

```bash
terraform -chdir=infra init -backend=false
```

The `-backend=false` option avoids configuring a remote Terraform state
backend.

### Format the Terraform files

```bash
terraform -chdir=infra fmt
```

To check formatting without changing files:

```bash
terraform -chdir=infra fmt -check -recursive
```

### Validate the Terraform configuration

```bash
terraform -chdir=infra validate
```

Expected output:

```text
Success! The configuration is valid.
```

Terraform validation checks syntax and configuration structure. It does not
replace security or compliance policy checks.

### Create a Terraform plan

This project evaluates a Terraform plan without deploying infrastructure.

```bash
AWS_ACCESS_KEY_ID=dummy \
AWS_SECRET_ACCESS_KEY=dummy \
AWS_SESSION_TOKEN=dummy \
AWS_EC2_METADATA_DISABLED=true \
terraform -chdir=infra plan \
  -refresh=false \
  -lock=false \
  -out=tfplan
```

The Terraform provider is configured to skip AWS credential and account
validation for this demonstration.

Do not run:

```bash
terraform apply
```

The example contains fictional infrastructure values and is not intended for
deployment.

### Convert the plan to JSON

```bash
terraform -chdir=infra show -json tfplan > tfplan.json
```

The OPA policy evaluates this JSON representation of the Terraform plan.

### Validate the exception file

```bash
python3 scripts/check_exceptions.py
```

This checks that each exception has:

- A rule ID.
- A resource.
- An owner.
- A reason.
- Approval status.
- An expiration date.
- A ticket reference.

It also rejects expired exceptions.

### Run the compliance policy

```bash
python3 scripts/run_policy.py
```

If the policy detects violations, the output includes:

- The rule ID.
- The affected Terraform resource.
- The policy message.
- The PCI DSS or SOC 2 control mapping.

Example:

```text
Compliance policy failed:
- [SSH_OPEN_TO_WORLD] aws_security_group.application:
  SSH must not be open to the entire internet
  (PCI DSS 1.3 / SOC 2 CC6.6)
```

---

## Run the OPA policy tests

Check the policy syntax:

```bash
opa check policy/
```

Run the policy tests:

```bash
opa test policy/ -v
```

A result such as:

```text
PASS: 2/2
```

means that two tests were found and both passed.

The tests verify that:

- An insecure S3 public-access configuration is detected.
- SSH open to the world is detected.

---

## GitHub Actions workflow

The GitHub Actions workflow is located at:

```text
.github/workflows/compliance.yml
```

It runs on:

- Pull requests.
- Pushes to the `main` branch.

The workflow performs these checks:

1. Checks out the repository.
2. Sets up Terraform.
3. Sets up OPA.
4. Sets up Python.
5. Checks Terraform formatting.
6. Initializes Terraform.
7. Validates Terraform.
8. Creates a Terraform plan.
9. Converts the plan to JSON.
10. Validates exception metadata.
11. Runs OPA policy tests.
12. Runs the compliance policy.
13. Collects evidence.
14. Uploads the evidence as a workflow artifact.

---

## Demonstrated workflow behavior

### Demonstration 1: Blocked insecure pull request

The first test intentionally introduced insecure infrastructure:

- S3 public-access protections were disabled.
- SSH was opened to `0.0.0.0/0`.
- No exception was present.

The workflow failed during the compliance-policy step.

The reported violations included:

```text
S3_PUBLIC_ACCESS
SSH_OPEN_TO_WORLD
```

This demonstrated that insecure infrastructure changes can be blocked before
they are merged.

![Blocked insecure infrastructure change](docs/blocked-insecure-change.png)

---

### Demonstration 2: Approved exception

The S3 configuration was restored to a secure state while the fictional SSH
rule remained temporarily open.

The following exception was added:

```json
[
  {
    "rule_id": "SSH_OPEN_TO_WORLD",
    "resource": "aws_security_group.application",
    "owner": "security@example.com",
    "reason": "Temporary public SSH access is required for the fictional migration exercise.",
    "approved": true,
    "expires": "2099-12-31",
    "ticket": "DEMO-1001"
  }
]
```

The workflow passed because:

- The exception matched the policy rule.
- The exception matched the resource.
- The exception had an owner.
- The exception had a reason.
- The exception was approved.
- The exception had a ticket.
- The expiration date was in the future.

This demonstrated that exceptions can be temporary, documented, and evaluated
automatically.

### Approved exception workflow

![Approved exception workflow](docs/approved-exception1.png)

### Approved exception file

![Approved exception file](docs/approved-exception2.png)

---

### Demonstration 3: Expired exception

The exception expiration date was changed to a date in the past:

```json
"expires": "2025-12-31"
```

The workflow then failed during exception validation with a message similar to:

```text
EXPIRED EXCEPTION: SSH_OPEN_TO_WORLD on aws_security_group.application
expired on 2025-12-31
```

This demonstrated that an approved exception does not become permanent. Once
the expiration date passes, the pipeline rejects it.

![Expired exception](docs/expired-exception.png)

---

## Exception lifecycle

```text
Insecure infrastructure change
          |
          v
Policy blocks the pull request
          |
          v
Approved exception is added
          |
          v
Temporary exception allows the change
          |
          v
Exception expires
          |
          v
Pipeline fails again
```

An exception is not a way to permanently bypass security controls. It is a
time-limited, accountable approval.

---

## Evidence collection

The workflow collects evidence after each run, including failed runs.

The evidence includes:

- Repository name.
- Commit SHA.
- Workflow name.
- GitHub Actions run ID.
- Terraform validation result.
- Exception-validation result.
- Compliance-policy result.
- Collection timestamp.

The evidence is uploaded as a GitHub Actions artifact named:

```text
compliance-evidence
```

The generated evidence file is:

```text
evidence/compliance-result.json
```

In production, evidence should be stored in an approved, access-controlled,
and preferably immutable evidence repository.

---

## What I would do differently in production

This project is intentionally small and educational. In production, I would
make several improvements.

### Secure authentication

I would use GitHub Actions OIDC with short-lived AWS credentials instead of
static credentials or placeholder credentials.

### Evidence storage

I would store evidence in immutable object storage, such as an S3 bucket with
appropriate access controls and object retention.

### Exception governance

I would not allow unrestricted edits to a JSON exception file. Exceptions
would be connected to an approved ticketing or GRC system and would require
appropriate reviewers.

### Stronger approvals

High-risk exceptions would require two-person approval or approval from the
security and system-owner teams.

### Expiration notifications

The organization should receive notifications before an exception expires.

### Drift detection

CI checks only evaluate proposed changes. Production would also need drift
detection to identify manual changes made outside Terraform.

### Central control catalog

PCI DSS and SOC 2 mappings would be maintained in a versioned central control
catalog instead of being written directly into each policy rule.

### Additional security checks

I would add:

- Secret scanning.
- Dependency scanning.
- Container scanning.
- Static application security testing.
- Terraform provider security scanning.
- AWS Config or Security Hub controls.
- Branch protection.
- Required pull-request reviews.
- Reusable organization-wide workflows.

### Safer Terraform state management

Production Terraform state would be stored remotely with:

- Encryption.
- Versioning.
- Access control.
- Locking.
- Backup and recovery procedures.

---

## What I learned

The most important lesson was that policy validation alone is not enough.

A compliance exception needs:

- An owner.
- A reason.
- Approval.
- A ticket.
- An expiration date.

Without expiration, a temporary security bypass can quietly become permanent.

I also learned that compliance evidence should be generated as part of the
normal delivery process instead of being collected manually afterward. By
running the checks in GitHub Actions, the evidence is connected to a specific
commit, pull request, workflow run, and policy result.

Another lesson was that policy failures need to be understandable to
developers. A useful policy message should include:

- The rule ID.
- The affected resource.
- The failed requirement.
- The compliance control mapping.
- Enough information to guide remediation.

Finally, I learned that a portfolio project should show both successful and
failed cases. A green pipeline alone does not prove that a control works. The
blocked pull request, approved exception, and expired exception provide much
stronger evidence.

---

## Safety and scope

This repository uses fictional infrastructure values and is intended for
learning and demonstration purposes.

It does not require deploying resources to AWS.

Do not commit:

- AWS access keys.
- API tokens.
- Passwords.
- Private keys.
- Terraform state files.
- Terraform plan files.
- Personal information.
- Confidential company information.

The following files are intentionally ignored by Git:

```text
.terraform/
*.tfstate
*.tfstate.*
tfplan
tfplan.json
```

Do not use placeholder credentials with:

```bash
terraform apply
```

---

## Project status

Completed:

- Terraform infrastructure configuration.
- OPA compliance policies.
- PCI DSS and SOC 2 control mappings.
- GitHub Actions validation workflow.
- Blocked insecure pull request.
- Approved exception demonstration.
- Expired exception demonstration.
- Automated compliance evidence collection.
- OPA policy tests.

Potential future improvements:

- Add more policy tests.
- Add Checkov alongside OPA.
- Add branch protection rules.
- Add exception-expiration notifications.
- Add infrastructure drift detection.
- Store evidence in an immutable production system.