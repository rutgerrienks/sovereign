variable "target" { type = string }
variable "container_image" { type = string }

# Here we can add generic cloud registry/push logic if we have the credentials.
# For now, we create a generic docker build/push block that assumes a pre-configured Docker CLI.

resource "null_resource" "docker_push_generic" {
  triggers = {
    script_hash = filemd5("${path.root}/../download_and_infer.py")
    docker_hash = filemd5("${path.root}/../Dockerfile")
    image_name  = var.container_image
  }

  provisioner "local-exec" {
    command = <<EOT
      echo "Starting generic docker build and push for ${var.target}..."
      # We assume the user has already done 'docker login' for their specific registry
      docker build -t ${var.container_image} ${path.root}/..
      docker push ${var.container_image}
    EOT
  }
}

resource "null_resource" "generic_container_deploy" {
  provisioner "local-exec" {
    command = "echo Deploying Phase 2 Container to ${var.target} using image ${var.container_image}..."
  }

  depends_on = [null_resource.docker_push_generic]
}
