terraform {
  required_providers {
    scaleway = {
      source  = "scaleway/scaleway"
      version = "~> 2.0"
    }
    archive = {
      source  = "hashicorp/archive"
      version = "~> 2.0"
    }
  }
}

variable "scw_project_id" { type = string }
variable "gemini_api_key" { type = string }

resource "scaleway_function_namespace" "main" {
  name        = "agent-namespace"
  description = "Namespace for LLM Agent"
}

data "archive_file" "agent_zip" {
  type        = "zip"
  output_path = "${path.module}/agent_package_v4.zip"

  source {
    content  = file("${path.root}/../agent.py")
    filename = "agent.py"
  }

  source {
    content  = file("${path.root}/../requirements.txt")
    filename = "requirements.txt"
  }
}

resource "scaleway_function" "main" {
  name                  = "lightweight-agent"
  namespace_id          = scaleway_function_namespace.main.id
  runtime               = "python310"
  handler               = "agent.get_llm_response"
  privacy               = "public"
  min_scale             = 1
  max_scale             = 1
  memory_limit          = 512
  timeout               = 30
  zip_file              = data.archive_file.agent_zip.output_path
  zip_hash              = data.archive_file.agent_zip.output_base64sha256
  
  environment_variables = {
    GEMINI_API_KEY = var.gemini_api_key
  }
}

# This is a trick: use a null_resource to trigger feedback about the deployment
resource "null_resource" "force_deploy" {
  triggers = {
    zip_hash = data.archive_file.agent_zip.output_base64sha256
  }

  provisioner "local-exec" {
    command = "echo Deployment triggered for function ${scaleway_function.main.id}. Please check the console if status is not 'ready' within 1 minute."
  }

  depends_on = [scaleway_function.main]
}

output "function_url" {
  value = scaleway_function.main.domain_name
}
