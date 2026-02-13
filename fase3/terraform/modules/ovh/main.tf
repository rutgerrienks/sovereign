terraform {
  required_providers {
    openstack = {
      source  = "terraform-provider-openstack/openstack"
      version = "~> 1.50"
    }
  }
}

variable "image_name" { type = string }
variable "instance_type" { type = string }
variable "llm_api_url" { type = string }

resource "openstack_compute_instance_v2" "fase3_ovh" {
  name            = "fase3-rag-ovh"
  image_name      = "Ubuntu 22.04" # Basic image, we'll use cloud-init to run docker
  flavor_name     = var.instance_type
  key_pair        = "mykey" # User should have this setup

  user_data = <<-EOT
    #cloud-config
    runcmd:
      - apt-get update
      - apt-get install -y docker.io docker-compose
      - # Clone repo or pull image and run docker-compose
      - # This is a simplified example
  EOT
}
