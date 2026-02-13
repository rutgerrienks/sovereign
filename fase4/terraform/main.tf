terraform {
  required_providers {
    scaleway = {
      source  = "scaleway/scaleway"
      version = "~> 2.0"
    }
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

provider "scaleway" {
  project_id = var.scw_project_id
  region     = var.scw_region
}

provider "hcloud" {
  token = var.hcloud_token != "" ? var.hcloud_token : "0000000000000000000000000000000000000000000000000000000000000000"
}

# Provider for OpenStack based clouds (OVH, OTC)
provider "openstack" {
  auth_url    = var.os_auth_url
  region      = var.os_region
  tenant_name = var.os_tenant_name
  user_name   = var.os_user_name
  password    = var.os_password
}

resource "random_id" "suffix" {
  byte_length = 4
}

# --- Scaleway Implementation ---
resource "scaleway_container_namespace" "fase4" {
  count       = var.deployment_target == "scaleway" ? 1 : 0
  name        = "fase4-auditor-${random_id.suffix.hex}"
  description = "Namespace for Phase 4 Compliance Auditor"
}

resource "scaleway_container" "n8n" {
  count          = var.deployment_target == "scaleway" ? 1 : 0
  name           = "fase4-auditor"
  namespace_id   = scaleway_container_namespace.fase4[0].id
  registry_image = "docker.n8n.io/n8nio/n8n:latest"
  deploy         = true
  port           = 5678
  privacy        = "public"
  cpu_limit      = 1000
  memory_limit   = 2048
  
  environment_variables = {
    N8N_PORT     = "5678"
    NODE_ENV     = "production"
  }
}

# --- Generic VM Implementation (OVH, OTC, Hetzner) ---
# NOTE: If you use OVH, OTC or Hetzner, you need to configure your SSH keys 
# and potentially adjust the image names in the modules.
module "generic_vm" {
  count             = contains(["ovh", "otc", "hetzner"], var.deployment_target) ? 1 : 0
  source            = "./modules/generic"
  target            = var.deployment_target
  instance_type     = var.instance_type
}

