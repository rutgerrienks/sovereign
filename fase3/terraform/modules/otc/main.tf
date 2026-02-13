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

resource "openstack_compute_instance_v2" "fase3_otc" {
  name            = "fase3-rag-otc"
  image_name      = "Ubuntu 22.04"
  flavor_name     = var.instance_type

  user_data = <<-EOT
    #cloud-config
    runcmd:
      - apt-get update
      - apt-get install -y docker.io docker-compose
  EOT
}
