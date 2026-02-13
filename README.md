# 🛡️ Sovereignty Hackathon: The Journey to Digital Autonomy

Welcome to the Sovereignty Hackathon! In this repo, we build a fully sovereign AI system step by step. We start with the convenience of the cloud and end with an infrastructure that is 100% under your control, running on European soil.

---

## 🛤️ The Path to Sovereignty

In this project, you will go through four phases. With each step, the level of control increases and the dependence on non-European parties decreases.

| Phase | Focus | AI Model | Sovereignty Level |
|-------|-------------|----------|-------------|
| **Phase 1** | The Start | Google Gemini | **Medium** (Hybrid) - Container on EU-infra, LLM via API. |
| **Phase 2** | The Engine | Local Qwen 2.5 | **High** - Your own LLM engine on your own infra. |
| **Phase 3** | The Memory | Qdrant + Qwen | **Very High** - Your own data, securely vectorized. |
| **Phase 4** | The Auditor | n8n + BIO-Scan | **Maximum** - Fully automated audit chain. |

---

## 🚀 Getting Started: Your Journey in 4 Steps

We follow a **"Local First, Cloud Second"** approach. This means you first get each phase working on your own machine before pushing it to the European cloud.

### Step 0: Preparation (Cloud Provider)

You have been assigned a specific **Cloud Provider** for this hackathon. The intention is that you deploy the applications from the four phases on the infrastructure of this provider.

#### ⚙️ Cloud Configuration & Setting up .env

To be able to deploy, you must configure the correct settings in your `.env` file:

1.  **Copy the example**: `cp .env-example .env`
2.  **Choose your target**: Set `DEPLOYMENT_TARGET` to the name of your provider (e.g., `scaleway`, `ovh`, `hetzner`, etc.).
3.  **Fill in credentials**: Find the section for your provider in the `.env` file and fill in the required API keys, project IDs, or OpenStack credentials.
4.  **Synchronize settings**: We use one central `.env` file. Synchronize this with all Terraform folders by running the following command:
    ```bash
    python sync_vars.py
    ```
    *Repeat this every time you change something in your `.env`!*

#### 🏗️ Deployment Strategy

The different phases have different infrastructure requirements:
*   **Phases 1 & 3**: Can often run **Serverless** (e.g., Scaleway Containers or Cloud Run-like).
*   **Phase 2**: Requires **an actual Instance (VM)** with sufficient RAM (minimum 4GB) because the local LLM model is heavy.

#### 🛠️ Terraform & Manual Deployment

*   **Terraform**: In the `terraform/` folder of each phase, you will find examples for different providers (such as Scaleway, Hetzner, OVH). Use these as a starting point.

**Key points for Terraform:**
*   **Resource Specification**: Pay attention to the `instance_type` or `container_size`. Phase 2 requires more resources than Phase 1.
*   **Cloud-specific Configuration**: The provided Terraform scripts are starting points. You often need to adapt them to your specific cloud provider (e.g., the correct `image` names for VMs, SSH keys, or specific regions/zones).
*   **Dependencies**: Use `depends_on` or refer to outputs of other resources to ensure the correct order (e.g., first the Registry, then the Container).
*   **Cross-Phase Connectivity (Phase 3)**:
    *   Phase 3 needs the **LLM Engine from Phase 2** and a **Qdrant database**.
    *   In `fase3/terraform/main.tf`, `terraform_remote_state` is used to retrieve the URL of the Phase 2 deployment.
    *   Ensure that the network settings (security groups/firewalls) of your cloud provider allow Phase 3 to communicate with the IP/URL of Phase 2 and the database.

*   **Manual Deployment**: If your provider does not work well with the included Terraform scripts, you can deploy the containers manually:
    1.  Build the Docker image locally.
    2.  Push the image to your provider's Container Registry.
    3.  Start a container (Phase 1, 3, 4) or a VM with Docker (Phase 2) on the provider's platform.
    4.  Ensure the correct environment variables (from your `.env`) are set on the cloud platform.

👉 **[Read the full Preparation (preparation.md)](preparation.md)**

### Step 1: Laying the Foundation (Docker)
Before you start the phases, start the shared infrastructure. These are the "heavy" components you need all day: the **Sovereign LLM Engine** and the **Qdrant Vector Database**.

```bash
docker compose -f docker-compose.infra.yml up -d
```
*   **Check the engine**: Go to http://localhost:8083. Wait until the logs say "Ready". This may take a few minutes (downloading the model).

---

## Step 2: Going Through the Phases

Each phase builds on the previous one. For each phase, you follow the cycle: **Run locally** -> **Test UI** -> **Cloud deployment**.

### 1️⃣ Phase 1: The Smart Agent (The Baseline)
**Goal**: Build a chatbot to test interaction and UI via the Gemini API.
*   **Run Locally**: `cd fase1 && docker compose up -d`
*   **Action**: Open http://localhost:8081. Ask a question and see Gemini in action.
*   **Sovereignty**: Medium (Hybrid). The container runs on EU-infra, but the LLM logic is external.
*   **Cloud Deployment**: Go to `fase1/terraform` and run `terraform apply`.

### 2️⃣ Phase 2: The Sovereign Engine (The Engine)
**Goal**: Replace the external API with your own local model (Qwen 2.5).
*   **Run Locally**: `docker compose -f docker-compose.infra.yml up -d` (already done in Step 1!)
*   **⚠️ Note**: Building and deploying this phase can take **up to 30 minutes** (due to downloading and pushing the Qwen model of ~3GB). Time for a good break! ☕
*   **Action**: Open http://localhost:8083. You will see the "Sovereignty Scanner". The AI logic now runs 100% in your container.
*   **Sovereignty**: High. No data goes to Google anymore.
*   **Cloud Deployment**: Go to `fase2/terraform` and run `terraform apply`. (Minimum 4GB RAM needed!)
*   **Resources**: Phase 2 downloads a ~3GB AI model. Ensure you have a stable internet connection and at least 10GB of free disk space.
*   **Cloud Costs**: Be aware that spinning up VMs (Phase 2) costs money. Remember to run `terraform destroy` at the end of the day or when you're done testing.
*   **SSH Access**: For Phase 2 VMs, ensure your local IP is allowed in the Security Group/Firewall of your cloud provider for port 22 (SSH).

### 3️⃣ Phase 3: The Sovereign RAG System (The Memory)
**Goal**: Give the AI knowledge about your own specific documents via Qdrant.
*   **Run Locally**: `cd fase3 && docker compose up -d`
*   **⚠️ Note**: Deploying this phase to the cloud can also take **up to 30 minutes** due to the size of the images.
*   **Action**: Open http://localhost:8501. Upload a text file and watch the progress bar track vectorization. Then ask questions about the document.
*   **Sovereignty**: Very High. Both model and database are private.
*   **Cloud Deployment**: Go to `fase3/terraform` and run `terraform apply`. This also pushes your local Docker images to the cloud registry.

### 4️⃣ Phase 4: The Automated BIO-Auditor (The Controller)
**Goal**: Use n8n to automate a full compliance check on your own infra.
*   **Setup**: 
    1. Start n8n: `cd fase4 && docker compose up -d`.
    2. Open **n8n**: http://localhost:5678 and create an account.
    3. **Import**: Click on the three dots in the top right -> *Import from File* -> Choose `fase4/bio_scan_workflow.json`.
*   **Action**: Click on the **Form Trigger** node, copy the "Form URL" and open it. Choose a provider and start the audit!
*   **🔗 Link with Sovereign LLM**: To let n8n talk to your local model (Phase 2):
    1.  Ensure Phase 2 is running (`docker-compose.infra.yml`).
    2.  In the n8n workflow, find the node named **"Sovereign LLM"** (usually an HTTP Request node).
    3.  Set the URL to `http://llm:8080/generate` (if in the same Docker network) or the public URL of your Phase 2 deployment in the cloud.
*   **Sovereignty**: Maximum. An autonomous auditor on your own soil.
*   **Cloud Deployment**: Go to `fase4/terraform` and run `terraform apply`.

---

## 🏆 The "Sovereign Master" Challenges

Are you ready with the basics? Go for gold with these challenges:

### Challenge A: The Prompt Engineer
Improve audit quality by refining the system prompt in `fase4/backend/main.py` or by expanding the n8n workflow with more sources.

### Challenge B: Multi-Model Orchestration
Expand n8n so the audit is done by two different local models (e.g., Qwen and a small Llama). Let n8n mark the differences in score.

### Challenge C: The Compliance Visualizer
Build a real-time dashboard in n8n that visualizes the BIO scores in a Spider Chart or graph.

---

## 🧹 Cleanup (Cloud)
Done hacking in the cloud? Don't forget to destroy everything to save costs:
`terraform destroy` in each phase folder.

---

**Good luck, hackers! Build towards a sovereign future.** 🚀




