terraform {
  required_version = ">= 1.7.0"

  required_providers {
    linode = {
      source  = "linode/linode"
      version = ">= 2.30.0, < 3.0.0"
    }
  }
}

provider "linode" {
  # Reads LINODE_TOKEN from the environment.
  # This foundation configuration intentionally provisions no resources.
}
