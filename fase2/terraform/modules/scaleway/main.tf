terraform {
  required_providers {
    scaleway = {
      source  = "scaleway/scaleway"
      version = "~> 2.0"
    }
  }
}

variable "scw_project_id" { type = string }
variable "container_image" { type = string }

resource "random_id" "suffix" {
  byte_length = 4
}

resource "scaleway_container_namespace" "main" {
  name        = "fase2-llm-${random_id.suffix.hex}"
  description = "Namespace for Phase 2 LLM"
}

resource "scaleway_registry_namespace" "main" {
  name        = "reg-fase2-${random_id.suffix.hex}"
  description = "Registry for Phase 2 images"
  is_public   = false
}

resource "null_resource" "docker_push" {
  triggers = {
    script_hash = filemd5("${path.root}/../unified_service.py")
    docker_hash = filemd5("${path.root}/../Dockerfile")
    image_tag   = var.container_image
  }

  provisioner "local-exec" {
    command = <<EOT
      $secret = $env:SCW_SECRET_KEY
      if (-not $secret) {
          if (Test-Path "${path.root}/../../.env") {
              $lines = Get-Content "${path.root}/../../.env" | Select-String "SCW_SECRET_KEY="
              if ($lines) {
                  $line = $lines[0].ToString()
                  if ($line.Contains("=")) {
                      $secret = $line.Split("=", 2)[1].Trim().Trim('"').Trim("'")
                  }
              }
          }
      }
      if (-not $secret) { throw "SCW_SECRET_KEY not found!" }

      docker login rg.fr-par.scw.cloud -u nologin -p $secret
      docker build -t ${scaleway_registry_namespace.main.endpoint}/fase2-llm:latest ${path.root}/..
      docker push ${scaleway_registry_namespace.main.endpoint}/fase2-llm:latest
    EOT
    interpreter = ["powershell", "-Command"]
  }

  depends_on = [scaleway_registry_namespace.main]
}

resource "scaleway_container" "main" {
  name           = "fase2-llm"
  namespace_id   = scaleway_container_namespace.main.id
  registry_image = "${scaleway_registry_namespace.main.endpoint}/fase2-llm:latest"
  deploy         = true
  port           = 8080
  privacy        = "public"
  cpu_limit      = 2000
  memory_limit   = 8000 # Increased to 8000MB (8GB) to accommodate LLM, with CPU adjusted for Scaleway limits (max 4x CPU)
  timeout        = 600

  depends_on = [null_resource.docker_push]
}

output "container_url" {
  value = scaleway_container.main.domain_name
}

output "registry_endpoint" {
  value = scaleway_registry_namespace.main.endpoint
}