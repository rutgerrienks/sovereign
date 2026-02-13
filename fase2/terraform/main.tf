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

# --- Scaleway Implementation ---
module "scaleway_container" {
  count           = (var.deployment_target == "scaleway" && var.deployment_mode == "container") ? 1 : 0
  source          = "./modules/scaleway"
  scw_project_id  = var.scw_project_id
  container_image = var.container_image
}

module "scaleway_instance" {
  count             = (var.deployment_target == "scaleway" && var.deployment_mode == "instance") ? 1 : 0
  source            = "./modules/scaleway_instance"
  scw_project_id    = var.scw_project_id
  scw_secret_key    = var.scw_secret_key
  registry_endpoint = "rg.fr-par.scw.cloud/reg-fase2-48868f9e" # Using existing registry for consistency
}

# --- Generic Cloud Implementation ---
module "generic_container" {
  count           = contains(["ovh", "nebul", "leafcloud", "stackit", "glbnxt", "otc", "hetzner"], var.deployment_target) ? 1 : 0
  source          = "./modules/generic"
  target          = var.deployment_target
  instance_type   = var.instance_type
}

