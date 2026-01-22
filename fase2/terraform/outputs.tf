output "container_url" {
  description = "The URL of the deployed AI container."
  value       = var.deployment_target == "scaleway" ? module.scaleway_container[0].container_url : "Container on ${var.deployment_target} is booting..."
}
