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
  }
}

provider "scaleway" {
  project_id = var.scw_project_id
  region     = var.scw_region
}

# --- Scaleway Implementation ---
module "scaleway_container" {
  count           = var.deployment_target == "scaleway" ? 1 : 0
  source          = "./modules/scaleway"
  scw_project_id  = var.scw_project_id
  container_image = var.container_image
}

# --- Generic Cloud Implementation ---
module "generic_container" {
  count           = contains(["ovh", "nebul", "leafcloud", "stackit", "glbnxt"], var.deployment_target) ? 1 : 0
  source          = "./modules/generic"
  target          = var.deployment_target
  container_image = var.container_image
}
