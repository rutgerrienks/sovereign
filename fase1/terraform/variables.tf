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

variable "gemini_api_key" {
  description = "Your Google Gemini API Key."
  type        = string
  sensitive   = true
}
