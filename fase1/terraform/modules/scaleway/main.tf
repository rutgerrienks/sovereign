terraform {
  required_providers {
    scaleway = {
      source  = "scaleway/scaleway"
      version = "~> 2.0"
    }
  }
}

variable "scw_project_id" { type = string }
variable "gemini_api_key" { type = string }

resource "random_id" "suffix" {
  byte_length = 4
}

resource "scaleway_container_namespace" "fase1" {
  name        = "fase1-agent-${random_id.suffix.hex}"
  description = "Namespace for Phase 1 Gemini Agent"
}

resource "scaleway_registry_namespace" "fase1" {
  name        = "reg-fase1-${random_id.suffix.hex}"
  description = "Registry for Phase 1 images"
  is_public   = false
}

resource "null_resource" "docker_push" {
  triggers = {
    script_hash = filemd5("${path.root}/../agent.py")
    docker_hash = filemd5("${path.root}/../Dockerfile")
    api_key     = var.gemini_api_key
  }

  provisioner "local-exec" {
    command = <<EOT
      $secret = ""
      if ($env:SCW_SECRET_KEY) { $secret = $env:SCW_SECRET_KEY }
      elseif (Test-Path "${path.root}/../../.env") {
          $line = (Get-Content "${path.root}/../../.env" | Select-String "SCW_SECRET_KEY=")
          if ($line) { $secret = $line.ToString().Split("=", 2)[1].Trim().Trim('"').Trim("'") }
      }
      if (-not $secret) { throw "SCW_SECRET_KEY not found!" }

      docker login rg.fr-par.scw.cloud -u nologin -p $secret
      docker build -t ${scaleway_registry_namespace.fase1.endpoint}/fase1-agent:latest ${path.root}/..
      docker push ${scaleway_registry_namespace.fase1.endpoint}/fase1-agent:latest
    EOT
    interpreter = ["powershell", "-Command"]
  }

  depends_on = [scaleway_registry_namespace.fase1]
}

resource "scaleway_container" "agent" {
  name           = "fase1-agent"
  namespace_id   = scaleway_container_namespace.fase1.id
  registry_image = "${scaleway_registry_namespace.fase1.endpoint}/fase1-agent:latest"
  deploy         = true
  port           = 8080
  privacy        = "public"
  cpu_limit      = 500
  memory_limit   = 1024
  timeout        = 60

  environment_variables = {
    GEMINI_API_KEY = var.gemini_api_key
  }

  depends_on = [null_resource.docker_push]
}

output "agent_url" {
  value = scaleway_container.agent.domain_name
}
