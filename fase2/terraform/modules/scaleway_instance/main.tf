terraform {
  required_providers {
    scaleway = {
      source  = "scaleway/scaleway"
      version = "~> 2.0"
    }
  }
}

variable "scw_project_id" { type = string }
variable "registry_endpoint" { type = string }
variable "scw_secret_key" { type = string }

resource "scaleway_account_ssh_key" "main" {
  name       = "sovereign-key"
  public_key = "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIEcF7k9+1eyzBQpOwHtnRDM8WvoPfgimAxpHZ8kZ55mq nl\rrienks@NL-5CG3373NMW"
}

resource "scaleway_instance_ip" "public_ip" {
  project_id = var.scw_project_id
}

resource "scaleway_instance_security_group" "www" {
  name                    = "fase2-sg"
  inbound_default_policy  = "drop"
  outbound_default_policy = "accept"
  stateful                = true

  inbound_rule {
    action = "accept"
    port   = 8080
    protocol = "TCP"
  }

  inbound_rule {
    action = "accept"
    port   = 22
    protocol = "TCP"
  }
}

resource "scaleway_instance_server" "fase2_vm" {
  type              = "DEV1-XL" # 4 vCPU, 8GB RAM for stable LLM inference
  image             = "ubuntu_jammy"
  name              = "fase2-llm-vm"
  project_id        = var.scw_project_id
  ip_id             = scaleway_instance_ip.public_ip.id
  security_group_id = scaleway_instance_security_group.www.id

  user_data = {
    cloud-init = <<-EOT
      #cloud-config
      users:
        - name: root
          ssh_authorized_keys:
            - ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIEcF7k9+1eyzBQpOwHtnRDM8WvoPfgimAxpHZ8kZ55mq nl\rrienks@NL-5CG3373NMW
      write_files:
        - path: /root/start-service.sh
          permissions: '0755'
          content: |
            #!/bin/bash
            echo "Starting deployment script at $(date)"
            apt-get update
            apt-get install -y docker.io
            systemctl start docker
            systemctl enable docker
            echo "Logging in to registry..."
            docker login rg.fr-par.scw.cloud -u nologin -p ${var.scw_secret_key}
            echo "Pulling image..."
            docker pull ${var.registry_endpoint}/fase2-llm:latest
            echo "Stopping existing container if any..."
            docker stop fase2-llm || true
            docker rm fase2-llm || true
            echo "Starting container..."
            docker run -d -p 8080:8080 --restart always --name fase2-llm ${var.registry_endpoint}/fase2-llm:latest
            echo "Deployment finished at $(date)"
      runcmd:
        - /root/start-service.sh >> /root/deployment.log 2>&1
    EOT
  }
  
  depends_on = [scaleway_account_ssh_key.main]
}

output "instance_url" {
  value = "http://${scaleway_instance_ip.public_ip.address}:8080"
}
