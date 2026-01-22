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
  name        = "sovereign-scanner-${random_id.suffix.hex}"
  description = "Namespace for sovereign scanner containers"
}

# Note: We use the container namespace itself to host the image if possible, 
# but Scaleway requires a separate Registry Namespace for Docker images.
resource "scaleway_registry_namespace" "main" {
  name        = "registry-${random_id.suffix.hex}"
  description = "Registry for sovereign scanner images"
  is_public   = false
}

resource "null_resource" "docker_push" {
  triggers = {
    # Only push if the code changes (or the registry)
    script_hash = filemd5("${path.root}/../download_and_infer.py")
    docker_hash = filemd5("${path.root}/../Dockerfile")
    # force_push  = timestamp() # Only enable if push fails
  }

  provisioner "local-exec" {
    command = <<EOT
      # Check for SCW_SECRET_KEY in terminal session or .env file
      $secret = ""
      
      if ($env:SCW_SECRET_KEY) {
          $secret = $env:SCW_SECRET_KEY
          echo "Using SCW_SECRET_KEY from terminal environment."
      } elseif (-not $secret -and (Test-Path "${path.root}/../../.env")) {
          $line = (Get-Content "${path.root}/../../.env" | Select-String "SCW_SECRET_KEY=")
          if ($line) {
              $secret = $line.ToString().Split("=", 2)[1].Trim().Trim('"').Trim("'")
              echo "Using SCW_SECRET_KEY from .env file."
          }
      }
      
      if (-not $secret) {
          throw "SCW_SECRET_KEY not found! Please set it in terraform.tfvars, .env, or as an environment variable."
      }

      # Use the exact Scaleway push syntax (PowerShell variant)
      echo "Logging in to Scaleway Registry..."
      # DEBUG: Check secret length (not value) to see if it's correct
      echo "Secret length: $($secret.Length)"
      
      # Use simple login first to isolate the issue
      docker login rg.fr-par.scw.cloud -u nologin -p $secret
      if ($LASTEXITCODE -ne 0) { throw "Docker login failed!" }

      echo "Building image..."
      docker build -t ${scaleway_registry_namespace.main.endpoint}/sovereign-scanner:latest ${path.root}/..
      if ($LASTEXITCODE -ne 0) { throw "Docker build failed!" }

      echo "Pushing image..."
      docker push ${scaleway_registry_namespace.main.endpoint}/sovereign-scanner:latest
      if ($LASTEXITCODE -ne 0) { throw "Docker push failed!" }
    EOT
    interpreter = ["powershell", "-Command"]
  }

  depends_on = [scaleway_registry_namespace.main]
}

resource "scaleway_container" "main" {
  name           = "sovereign-scanner"
  namespace_id   = scaleway_container_namespace.main.id
  registry_image = "${scaleway_registry_namespace.main.endpoint}/sovereign-scanner:latest"
  port           = 8080
  privacy        = "public"
  cpu_limit      = 1000
  memory_limit   = 2048
  timeout        = 300 # Verhoogd naar 5 minuten voor zware AI modellen

  # Wait for the image to be pushed
  depends_on = [null_resource.docker_push]
}

output "container_url" {
  value = scaleway_container.main.domain_name
}

output "registry_endpoint" {
  value = scaleway_registry_namespace.main.endpoint
}
