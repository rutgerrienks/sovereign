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
    ovh = {
      source  = "ovh/ovh"
      version = "~> 0.30"
    }
    archive = {
      source  = "hashicorp/archive"
      version = "~> 2.0"
    }
  }
}

provider "scaleway" {
  project_id = var.scw_project_id
  region     = var.scw_region
}

# --- Scaleway Implementation ---
module "scaleway_function" {
  count          = var.deployment_target == "scaleway" ? 1 : 0
  source         = "./modules/scaleway"
  scw_project_id = var.scw_project_id
  gemini_api_key = var.gemini_api_key
}

# --- Generic OpenStack (Nebul, LeafCloud, etc.) ---
module "openstack_deployment" {
  count          = contains(["ovh", "nebul", "leafcloud", "stackit", "glbnxt"], var.deployment_target) ? 1 : 0
  source         = "./modules/generic_container"
  target         = var.deployment_target
  gemini_api_key = var.gemini_api_key
}
