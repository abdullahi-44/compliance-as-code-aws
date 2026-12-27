package terraform.compliance

import rego.v1


# PCI DSS 7.2 / SOC 2 CC6.1
# S3 public ACL blocking must be enabled.
violations contains violation if {
  some resource in input.resource_changes
  resource.type == "aws_s3_bucket_public_access_block"

  resource.change.after.block_public_acls == false

  not excepted(
    "S3_PUBLIC_ACCESS",
    resource.address
  )

  violation := {
    "rule_id": "S3_PUBLIC_ACCESS",
    "control": "PCI DSS 7.2 / SOC 2 CC6.1",
    "resource": resource.address,
    "message": "S3 public ACL blocking must be enabled",
  }
}

# PCI DSS 7.2 / SOC 2 CC6.1
# S3 public bucket policies must be blocked.
violations contains violation if {
  some resource in input.resource_changes
  resource.type == "aws_s3_bucket_public_access_block"

  resource.change.after.block_public_policy == false

  not excepted(
    "S3_PUBLIC_ACCESS",
    resource.address
  )

  violation := {
    "rule_id": "S3_PUBLIC_ACCESS",
    "control": "PCI DSS 7.2 / SOC 2 CC6.1",
    "resource": resource.address,
    "message": "S3 public policy blocking must be enabled",
  }
}

# PCI DSS 3.6 / SOC 2 CC6.1
# Every S3 bucket must have an encryption configuration.
violations contains violation if {
  some resource in input.resource_changes
  resource.type == "aws_s3_bucket"

  not has_encryption_resource(
    resource.address,
    input.resource_changes
  )

  not excepted(
    "S3_ENCRYPTION",
    resource.address
  )

  violation := {
    "rule_id": "S3_ENCRYPTION",
    "control": "PCI DSS 3.6 / SOC 2 CC6.1",
    "resource": resource.address,
    "message": "S3 buckets must have server-side encryption",
  }
}

# PCI DSS 1.3 / SOC 2 CC6.6
# SSH must not be open to every IPv4 address.
violations contains violation if {
  some resource in input.resource_changes
  resource.type == "aws_security_group"

  some rule in resource.change.after.ingress
  rule.from_port <= 22
  rule.to_port >= 22
  rule.cidr_blocks[_] == "0.0.0.0/0"

  not excepted(
    "SSH_OPEN_TO_WORLD",
    resource.address
  )

  violation := {
    "rule_id": "SSH_OPEN_TO_WORLD",
    "control": "PCI DSS 1.3 / SOC 2 CC6.6",
    "resource": resource.address,
    "message": "SSH must not be open to the entire internet",
  }
}

has_encryption_resource(bucket_address, resources) if {
  some encryption in resources
  encryption.type == "aws_s3_bucket_server_side_encryption_configuration"

  bucket_parts := split(bucket_address, ".")
  encryption_parts := split(encryption.address, ".")

  bucket_parts[1] == encryption_parts[1]
}

excepted(rule_id, resource_address) if {
  some exception in input.exceptions
  exception.rule_id == rule_id
  exception.resource == resource_address
  exception.approved == true
  exception.expires >= input.current_date
}