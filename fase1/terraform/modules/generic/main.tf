terraform {
  required_providers {
    openstack = {
      source  = "terraform-provider-openstack/openstack"
      version = "~> 1.50"
    }
    hcloud = {
      source  = "hetznercloud/hcloud"
      version = "~> 1.45"
    }
  }
}

variable "target" { type = string }
variable "instance_type" { type = string }

# This is a simplified module for a Generic VM on OVH, OTC or Hetzner
# In a real scenario, this would use the OpenStack or HCloud provider to spin up a VM
# and install Docker / start the containers.

output "instance_ip" {
  value = "VM-Deployment-Pending-Configuration"
}
