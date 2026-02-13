variable "deployment_target" {
  type        = string
  description = "Cloud provider to deploy to (scaleway, ovh, otc, hetzner)"
  default     = "scaleway"
}

variable "scw_project_id" {
  type    = string
  default = ""
}

variable "scw_region" {
  type    = string
  default = "fr-par"
}

variable "gemini_api_key" {
  type    = string
  default = ""
}

variable "instance_type" {
  type    = string
  default = "d2-8"
}

# Hetzner
variable "hcloud_token" {
  type    = string
  default = ""
}

# OpenStack (OVH, OTC)
variable "os_auth_url" {
  type    = string
  default = ""
}

variable "os_region" {
  type    = string
  default = ""
}

variable "os_tenant_name" {
  type    = string
  default = ""
}

variable "os_user_name" {
  type    = string
  default = ""
}

variable "os_password" {
  type    = string
  default = ""
}
