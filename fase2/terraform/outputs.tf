output "container_url" {
  description = "The URL of the deployed AI container."
  value       = (var.deployment_target == "scaleway" && var.deployment_mode == "container") ? "https://${module.scaleway_container[0].container_url}" : (var.deployment_target == "scaleway" && var.deployment_mode == "instance") ? module.scaleway_instance[0].instance_url : (length(module.generic_container) > 0 ? module.generic_container[0].instance_ip : "")
}

output "instance_url" {
  description = "The URL of the deployed AI instance (VM)."
  value       = (var.deployment_target == "scaleway" && var.deployment_mode == "instance") ? module.scaleway_instance[0].instance_url : ""
}
