output "compliance_url" {
  description = "The URL of the Phase 4 Compliance Auditor (n8n)."
  value       = var.deployment_target == "scaleway" ? (length(scaleway_container.n8n) > 0 ? "https://${scaleway_container.n8n[0].domain_name}" : "") : (length(module.generic_vm) > 0 ? module.generic_vm[0].instance_ip : "")
}
