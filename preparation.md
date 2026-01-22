# Preparation Guide: Sovereignity Hackathon

This guide will walk you through setting up everything you need for the hackathon. We'll cover tools, API keys, and cloud provider accounts.

## 1. Tooling Installation

### Terraform
Terraform is used to "spin up" your infrastructure automatically.
*   **Download**: [Download Terraform](https://developer.hashicorp.com/terraform/downloads)
*   **Installation**: Extract the executable and add it to your system's PATH.
*   **Verify**: Open a terminal and run `terraform version`.

### Docker
Docker is used to package and run local AI models in containers.
*   **Download**: [Docker Desktop](https://www.docker.com/products/docker-desktop/)
*   **Installation**: Follow the installer and ensure it's running.
*   **Troubleshooting (Windows)**: If you see an error like `failed to connect to the docker API at npipe:////./pipe/dockerDesktopLinuxEngine`, it means the Docker Engine is not running.
    1.  **Start Docker Desktop**: Search for "Docker Desktop" in your Start menu and run it.
    2.  **Wait for Start**: Wait until the whale icon in your system tray (bottom right) is solid and says "Docker Desktop is running".
    3.  **WSL 2 Check**: If it still fails, go to Docker Desktop Settings -> General and ensure "Use the WSL 2 based engine" is checked.
    4.  **Terminal Restart**: After starting Docker, close and reopen your terminal/PowerShell window.
*   **Verify**: Run `docker version` in your terminal. You should see both "Client" and "Server" information. If you only see "Client" and an error, the engine is still not running.

### Python 3
Python is used for the Serverless agents.
*   **Download**: [Python.org](https://www.python.org/downloads/)
*   **Installation**: Make sure to check the box "Add Python to PATH" during installation.

---

## 2. AI API Key: Google Gemini

We use Google Gemini for the lightweight serverless agent.

1.  **Get your Key**: Go to [Google AI Studio](https://aistudio.google.com/).
2.  Log in with your Google account.
3.  Click on **"Get API key"**.
4.  Create a new API key in a new or existing project.
5.  **Save this key securely!** You will need it for your `.env` and `terraform.tfvars` files.

### Setting your Keys
Copy the `.env-example` in the project root to `.env`:
```bash
cp .env-example .env
```
Open the `.env` file and find the `GEMINI_API_KEY` line. Paste your key there. This allows you to test your agent locally without hardcoding any keys.

---

## 3. Cloud Provider Accounts

Depending on your assigned target, you will need to set up an account and retrieve credentials for one or more of these European cloud providers.

### Scaleway
1.  **Sign up**: [Console Scaleway](https://console.scaleway.com/register).
2.  **Project**: Note the default Project ID or create a new one in the dashboard.
3.  **API Keys**: Go to **IAM** -> **API Keys**. Generate a new key. Save the **Access Key** and **Secret Key**.

### STACKIT
1.  **Sign up**: [STACKIT Portal](https://portal.stackit.cloud/).
2.  **Project**: Create a project in the portal.
3.  **Service Account**: Create a Service Account, assign it 'Owner' or 'Editor' permissions, and generate a key (JSON or environment variables).

### OVHcloud
1.  **Sign up**: [OVHcloud Control Panel](https://www.ovh.com/manager/).
2.  **Public Cloud Project**: Create a "Public Cloud" project.
3.  **OpenStack Users**: Go to **Public Cloud** -> **Users & Roles**. Create a user and download the OpenStack RC file for credentials.

### Leafcloud
1.  **Sign up**: [Leafcloud Console](https://console.leaf.cloud/).
2.  **Credentials**: Leafcloud uses OpenStack. Go to **API Access** to download your OpenStack RC file or view credential details.

### NEBUL / GLBNXT
*Instructions for these providers usually involve receiving a specific login to their OpenStack-based or proprietary portals.*
1.  Access the portal provided by the organizers.
2.  Generate/retrieve API credentials (usually OpenStack compatible).

---

## 4. Setting up your Workspace

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/rutgerrienks/SovereignityHackathon.git
    cd SovereignityHackathon
    ```
2.  **Create your configuration**:
    Create a `terraform.tfvars` file in `fase1/terraform/` (and later in `fase2/terraform/`):
    ```hcl
    deployment_target = "scaleway" # or "stackit", "ovh", etc.
    scw_project_id    = "your-scw-project-id"
    gemini_api_key    = "your-gemini-key"
    # Add other provider-specific variables as needed
    ```

3.  **Authenticate in your Terminal**:
    Terraform needs to "log in" to your cloud. Set your secrets as environment variables:
    *   **Scaleway Example (Bash)**:
        ```bash
        export SCW_ACCESS_KEY="SCW..."
        export SCW_SECRET_KEY="your-secret"
        ```
    *   **OpenStack Based (OVH/Leafcloud/Nebul)**:
        Source your downloaded RC file: `source openrc.sh`
