variable "deployment_target" {
  description = "Target cloud: scaleway, ovh, nebul, stackit, leafcloud, glbnxt"
  type        = string
}

variable "scw_project_id" {
  description = "Your Scaleway Project ID."
  type        = string
  default     = ""
}

variable "scw_region" {
  description = "The Scaleway region to deploy resources."
  type        = string
  default     = "fr-par"
}

variable "container_image" {
  description = "The Docker image to deploy."
  type        = string
  default     = "rg.fr-par.scw.cloud/my-namespace/sovereign-scanner:latest"
}
