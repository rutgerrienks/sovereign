# Sovereignity Hackathon: Multi-Cloud LLM Deployment Guide

Welcome to the Sovereignity Hackathon! This repository guides you through deploying AI models on various European cloud providers, ensuring digital sovereignty.

In this project, we work in two phases to achieve full digital sovereignty step-by-step:

1.  **Phase 1: Serverless LLM Agent**: We deploy a function on a serverless environment that serves a website. This function makes a call to an LLM (such as Google Gemini) outside the cloud. This gives us the flexibility of serverless infrastructure while using a powerful external model.
2.  **Phase 2: Fully Sovereign AI**: We take it a step further by deploying a container on the cloud provider. This container runs a local Huggingface LLM that we interact with directly from the website. This way, we not only have sovereign infrastructure but also run the models locally within our own environment.

## 🚀 Getting Started

To ensure a smooth experience, please follow our step-by-step preparation guide first.

👉 **[Read the Preparation Guide (preparation.md)](preparation.md)**

The guide covers:
*   Installing required tools (Terraform, Docker, Python)
*   Creating accounts for Scaleway, STACKIT, OVHcloud, and others
*   Obtaining your Google Gemini API key
*   Setting up your local workspace and authentication

---

## 🛠️ Configuration

We use two types of configuration files:

1.  **Environment Variables (`.env`)**: 
    Copy the example file in the root directory and fill in your keys:
    ```bash
    cp .env-example .env
    ```
    This file is used for local testing and provides a central place for all your credentials.

2.  **Activate Credentials**:
    Before running any Terraform commands, you **must** load your credentials into your current terminal session. This allows automated scripts (like the Docker push) to authenticate with the cloud.
    *   **Bash**: `source .env`
    *   **PowerShell**: `$env:SCW_SECRET_KEY="your-secret-key"` (or copy the contents of `.env` into your session)

3.  **Terraform Variables (`terraform.tfvars`)**: 
    Used for cloud deployment. You will find `.tfvars.example` files in each phase's `terraform/` folder.

**CRITICAL**: You MUST set your `deployment_target` (e.g., `scaleway`, `ovh`, `stackit`, etc.) in your `terraform.tfvars` file. This tells the scripts which cloud provider to use.

---

## 🏗️ Phase 1: Serverless LLM Agent

In this phase, you deploy a Python-based agent that communicates with the Gemini API.

### 1. Configuration
```bash
cd fase1/terraform
# Copy the example and set your variables
cp terraform.tfvars.example terraform.tfvars
# Open terraform.tfvars and set your deployment_target and other credentials
```

### 2. Local Testing
Before deploying to the cloud, test your agent locally:
1.  `cd fase1`
2.  `pip install -r requirements.txt`
3.  Set your `GEMINI_API_KEY` environment variable.
4.  Run a test: `python -c "from agent import get_llm_response; print(get_llm_response({'queryStringParameters':{'prompt':'Hi'}}, {}))"`

### 3. Cloud Deployment
```bash
cd fase1/terraform
terraform init
terraform apply
```
After completion, Terraform will provide a `function_url`. 

#### 🔍 How to check if your function is running:
1.  **Wait for DNS**: It can take 1-2 minutes for the DNS to become active.
2.  **Cloud Console Check**: 
    *   For Scaleway, go to **Serverless** -> **Functions** and check your namespace.
    *   If the status is not **"Ready"**, you may need to click **"Deploy"** manually in the Scaleway Console.

---

## 🐳 Phase 2: Local AI (Containerized)

In this phase, we move from an external API to a locally hosted model running in a container: the **Sovereignity Scanner**.

### 1. Cloud Deployment (Full Automation)
The deployment is highly automated. Terraform will handle the building and pushing of your Docker image.

```bash
cd fase2/terraform
# Copy the example and set your variables
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars with your cloud details and container image URL
terraform init
terraform apply
```

#### Important Steps per Cloud:

*   **Scaleway Users**:
    The first time you run `terraform apply`, it might fail because the registry image doesn't exist yet. Run this targeted command first to create the registry and push the image:
    ```bash
    terraform apply -target="module.scaleway_container[0].null_resource.docker_push"
    ```
    Then run a regular `terraform apply` to finish the deployment.

*   **Other Clouds (OVH, STACKIT, etc.)**:
    1.  Ensure you have logged into your cloud's container registry: `docker login <your-registry-url>`
    2.  Set the full image path in your `terraform.tfvars` (e.g., `container_image = "<your-registry-url>/sovereign-scanner:latest"`).
    3.  Run `terraform apply`. Terraform will automatically build and push the image for you before deploying.

#### 🔍 How to check if your container is running:
1.  **Wait for DNS**: Just like Phase 1, the URL can take a minute to work.
2.  **Cloud Console Check**: 
    *   For Scaleway, go to **Serverless** -> **Containers** and check your namespace.
    *   **Manual Deployment**: Sometimes Terraform creates the resource but doesn't trigger the initial deployment. If the status is not **"Ready"**, click on your container and look for a **"Deploy"** button in the top right.
    *   Use the console to view **Logs** if the URL doesn't work. This will show any Python errors during startup.

---

## 🏆 The "Sovereign Master" Challenges

Finished early? Take your project to the next level with these challenges:

### Challenge A: The Professional Backend
Refactor the Sovereignity Scanner to use a professional API framework.
*   **Goal**: Replace the simple Flask setup with **FastAPI**.
*   **Bonus**: Create a separate frontend (using React or Vue) that communicates with your FastAPI backend.
*   **How to start**: Update your `requirements.txt` with `fastapi` and `uvicorn`, then refactor `download_and_infer.py`.

### Challenge B: The Browser-Enabled Agent
Give your agent "eyes" to analyze real websites.
*   **Goal**: Integrate a headless browser (like **Playwright** or **Selenium**) into your container.
*   **Task**: Make the agent visit the URL provided by the user, extract the text from the homepage, and perform the sovereignty analysis based on the actual content of the site.
*   **How to start**: Add `playwright` to your requirements and use `playwright install` in your Dockerfile.

---

## 🧹 Cleanup
To save resources and costs, always destroy your infrastructure when you are done:
```bash
terraform destroy
```

---

## 🙏 Thank You!

Thank you for participating in the Sovereignity Hackathon! By building on European infrastructure, you are helping to create a more transparent, independent, and secure digital future. 

For more information feel free to reach out!
Rutger

**Happy Hacking!** 🚀
