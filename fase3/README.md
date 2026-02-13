# Phase 3: Sovereign RAG System

Welcome to Phase 3! In this phase, we build a Retrieval-Augmented Generation (RAG) system that allows you to upload documents and chat with them using a sovereign infrastructure.

## 🏗️ Architecture

- **Frontend**: Streamlit-based chat interface and file uploader.
- **Backend**: FastAPI serving the RAG logic.
- **Vector Database**: Qdrant for storing and searching document embeddings.
- **Embedding Model**: `all-MiniLM-L6-v2` (running locally in the backend container).

## 🚀 Local Deployment (Docker Compose)

For testing purposes, you can run the entire stack locally:

```bash
cd fase3
docker-compose up --build
```

- Frontend: http://localhost:8501
- Backend: http://localhost:8000
- LLM Service: http://localhost:8080
- Qdrant: http://localhost:6333

## ☁️ Cloud Deployment (Terraform)
>>>>>>>


We've added support for:
- **OVH Cloud** (OpenStack)
- **Open Telekom Cloud** (OpenStack)
- **Hetzner Cloud**
- **Scaleway** (Serverless Containers)

### 1. Configuration

Copy the example and set your variables:
```bash
cd fase3/terraform
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars with your chosen provider's credentials
```

### 2. Deploy

```bash
terraform init
terraform apply
```

## 🛠️ Components

### Backend
The backend uses FastAPI and `sentence-transformers` for local embedding. It connects to Qdrant to store and retrieve document chunks.

### Frontend
The frontend is a Streamlit app that provides a user-friendly chat interface. It allows users to upload `.txt` files which are then processed by the backend.

## 🔒 Sovereignty Features
- **Local Embeddings**: No data leaves the container for embedding.
- **European Providers**: Deployment options on OVH, OTC, Hetzner, and Scaleway.
- **Full Control**: You own the vector database and the chat history.
