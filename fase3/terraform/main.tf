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

data "terraform_remote_state" "fase2" {
  backend = "local"

  config = {
    path = "${path.module}/../../fase2/terraform/terraform.tfstate"
  }
}

# --- OVH Cloud (OpenStack) ---
module "ovh_instance" {
  count           = var.deployment_target == "ovh" ? 1 : 0
  source          = "./modules/ovh"
  image_name      = var.container_image
  instance_type   = var.instance_type
  llm_api_url     = data.terraform_remote_state.fase2.outputs.container_url
}

# --- Open Telekom Cloud (OpenStack) ---
module "otc_instance" {
  count           = var.deployment_target == "otc" ? 1 : 0
  source          = "./modules/otc"
  image_name      = var.container_image
  instance_type   = var.instance_type
  llm_api_url     = data.terraform_remote_state.fase2.outputs.container_url
}

# --- Hetzner Cloud ---
module "hetzner_instance" {
  count           = var.deployment_target == "hetzner" ? 1 : 0
  source          = "./modules/hetzner"
  image_name      = var.container_image
  instance_type   = var.instance_type
  llm_api_url     = data.terraform_remote_state.fase2.outputs.container_url
}

# --- Scaleway ---
module "scaleway_container" {
  count           = var.deployment_target == "scaleway" ? 1 : 0
  source          = "./modules/scaleway"
  scw_project_id  = var.scw_project_id
  container_image = var.container_image
  llm_api_url     = data.terraform_remote_state.fase2.outputs.container_url
  scw_secret_key  = var.scw_secret_key
}
