terraform {
  required_providers {
    scaleway = {
      source  = "scaleway/scaleway"
      version = "~> 2.0"
    }
    openstack = {
      source  = "terraform-provider-openstack/openstack"
      version = "~> 1.50"
    }
    hcloud = {
      source  = "hetznercloud/hcloud"
      version = "~> 1.45"
    }
  }
}

variable "scw_project_id" { type = string }
variable "container_image" { type = string }
variable "llm_api_url" { type = string }
variable "scw_secret_key" {
  type    = string
  default = ""
}

resource "random_id" "suffix" {
  byte_length = 4
}

resource "scaleway_container_namespace" "fase3" {
  name        = "fase3-rag-${random_id.suffix.hex}"
  description = "Phase 3 RAG system"
}

# --- Qdrant Vector DB ---
resource "scaleway_container" "qdrant" {
  name            = "fase3-qdrant"
  namespace_id    = scaleway_container_namespace.fase3.id
  registry_image  = "qdrant/qdrant:latest"
  deploy          = true
  port            = 6333
  cpu_limit       = 1000
  memory_limit    = 2048
}

# --- Build & Push Logic ---
resource "null_resource" "docker_push" {
  triggers = {
    backend_hash = sha1(join("", [for f in fileset("${path.root}/../backend", "**") : filebase64sha256("${path.root}/../backend/${f}")]))
    frontend_hash = sha1(join("", [for f in fileset("${path.root}/../frontend", "**") : filebase64sha256("${path.root}/../frontend/${f}")]))
    namespace_id = scaleway_container_namespace.fase3.id
  }

  provisioner "local-exec" {
    command = <<EOT
      $secret = "${var.scw_secret_key}"
      if (-not $secret) {
        if ($env:SCW_SECRET_KEY) { $secret = $env:SCW_SECRET_KEY }
        elseif (Test-Path "${path.root}/../../.env") {
            $line = (Get-Content "${path.root}/../../.env" | Select-String "SCW_SECRET_KEY=")
            if ($line) { 
                $parts = $line.ToString().Split("=", 2)
                if ($parts.Length -eq 2) {
                    $secret = $parts[1].Trim().Trim('"').Trim("'")
                }
            }
        }
      }
      if (-not $secret) { throw "SCW_SECRET_KEY not found!" }
      Write-Host "Attempting docker login..."
      docker login rg.fr-par.scw.cloud -u nologin -p $secret
      
      # Build & Push Backend
      docker build -t ${scaleway_container_namespace.fase3.registry_endpoint}/rag-backend:latest ${path.root}/../backend
      docker push ${scaleway_container_namespace.fase3.registry_endpoint}/rag-backend:latest

      # Build & Push Frontend
      docker build -t ${scaleway_container_namespace.fase3.registry_endpoint}/rag-frontend:latest ${path.root}/../frontend
      docker push ${scaleway_container_namespace.fase3.registry_endpoint}/rag-frontend:latest
      
      # Wait a few seconds for registry consistency
      Start-Sleep -Seconds 10
    EOT
    interpreter = ["powershell", "-Command"]
  }
}

resource "scaleway_container" "backend" {
  name            = "fase3-backend"
  namespace_id    = scaleway_container_namespace.fase3.id
  registry_image  = "${scaleway_container_namespace.fase3.registry_endpoint}/rag-backend:latest"
  deploy          = true
  port            = 8000
  cpu_limit       = 1000
  memory_limit    = 1024

  environment_variables = {
    QDRANT_HOST = "https://${scaleway_container.qdrant.domain_name}"
    QDRANT_PORT = "443"
    LLM_API_URL = "${var.llm_api_url}/generate"
  }

  depends_on = [null_resource.docker_push]
}

resource "scaleway_container" "frontend" {
  name            = "fase3-frontend"
  namespace_id    = scaleway_container_namespace.fase3.id
  registry_image  = "${scaleway_container_namespace.fase3.registry_endpoint}/rag-frontend:latest"
  deploy          = true
  port            = 8501
  cpu_limit       = 1000
  memory_limit    = 1024

  environment_variables = {
    BACKEND_URL = "https://${scaleway_container.backend.domain_name}"
  }

  depends_on = [null_resource.docker_push]
}

output "container_url" {
  value = "https://${scaleway_container.frontend.domain_name}"
}
