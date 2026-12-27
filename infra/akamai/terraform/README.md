# Akamai Cloud Terraform

This directory is the starting point for infrastructure-as-code.

It uses the Linode Terraform provider for Akamai Cloud resources such as Cloud Compute and Cloud Firewall. It intentionally contains no billable resources.

## Local validation

Install Terraform, then run:

```bash
terraform init
terraform fmt -check
terraform validate
terraform plan
```

The provider can read `LINODE_TOKEN` from the environment when authenticated operations are required. Do not place tokens in Terraform files or commit variable files containing secrets.

## Provisioning policy

Do not add billable resources or run `terraform apply` until:
1. Account eligibility and available credits are verified.
2. Current service pricing and credit expiry are checked.
3. A resource-by-resource cost estimate is reviewed.
4. The repository owner explicitly approves provisioning.

Cloud resources are not required for local development or CI.
