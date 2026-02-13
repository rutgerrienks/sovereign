output "rag_frontend_url" {
  description = "The URL of the Phase 3 RAG frontend."
  value       = var.deployment_target == "scaleway" ? module.scaleway_container[0].container_url : ""
}
