output "function_url" {
  description = "The Invoke URL of the deployed AI agent (use this for testing)."
  value       = var.deployment_target == "scaleway" ? "https://${module.scaleway_function[0].function_url}" : "Deployment on ${var.deployment_target} in progress..."
}
