terraform {
  required_providers {
    hcloud = {
      source  = "hetznercloud/hcloud"
      version = "~> 1.45"
    }
  }
}

variable "image_name" { type = string }
variable "instance_type" { type = string }
variable "llm_api_url" { type = string }

resource "hcloud_server" "fase3_hetzner" {
  name        = "fase3-rag-hetzner"
  image       = "ubuntu-22.04"
  server_type = var.instance_type
  location    = "fsn1"

  user_data = <<-EOT
    #cloud-config
    runcmd:
      - apt-get update
      - apt-get install -y docker.io docker-compose
  EOT
}
