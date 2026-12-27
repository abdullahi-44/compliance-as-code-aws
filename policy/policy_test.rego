package terraform.compliance_test

import rego.v1

test_public_access_violation if {
  violations := data.terraform.compliance.violations with input as {
    "current_date": "2026-12-23",
    "exceptions": [],
    "resource_changes": [
      {
        "address": "aws_s3_bucket_public_access_block.example",
        "type": "aws_s3_bucket_public_access_block",
        "change": {
          "after": {
            "block_public_acls": false,
            "block_public_policy": false
          }
        }
      }
    ]
  }

  count(violations) == 2
}

test_valid_exception_suppresses_violation if {
  violations := data.terraform.compliance.violations with input as {
    "current_date": "2026-12-23",
    "exceptions": [
      {
        "rule_id": "SSH_OPEN_TO_WORLD",
        "resource": "aws_security_group.example",
        "owner": "security@example.com",
        "reason": "Temporary migration",
        "approved": true,
        "expires": "2026-12-31",
        "ticket": "DEMO-1001"
      }
    ],
    "resource_changes": [
      {
        "address": "aws_security_group.example",
        "type": "aws_security_group",
        "change": {
          "after": {
            "ingress": [
              {
                "from_port": 22,
                "to_port": 22,
                "cidr_blocks": ["0.0.0.0/0"]
              }
            ]
          }
        }
      }
    ]
  }

  count(violations) == 0
}
