variable "deployment_target" {
  type        = string
  description = "Cloud provider to deploy to (scaleway, ovh, otc, hetzner)"
}

variable "container_image" {
  type        = string
  description = "Docker image to deploy"
  default     = "sovereign-rag:latest"
}

variable "instance_type" {
  type    = string
  default = "d2-8" # Example for OVH
}

# Scaleway
variable "scw_project_id" {
  type    = string
  default = ""
}

variable "scw_region" {
  type    = string
  default = "fr-par"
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

variable "llm_api_url" {
  type        = string
  description = "The URL of the Phase 2 LLM"
  default     = "http://localhost:8080" # Default for local testing
}

variable "gemini_api_key" {
  type    = string
  default = ""
}

variable "scw_secret_key" {
  type    = string
  default = ""
}
