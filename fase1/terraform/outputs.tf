output "agent_url" {
  description = "The Invoke URL of the deployed AI agent (use this for testing)."
  value       = var.deployment_target == "scaleway" ? (length(module.scaleway_deployment) > 0 ? "https://${module.scaleway_deployment[0].agent_url}" : "") : (length(module.generic_vm) > 0 ? module.generic_vm[0].instance_ip : "")
}
