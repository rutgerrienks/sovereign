import os
import uvicorn
import requests
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List
import shutil
import json
import asyncio
from qdrant_client import QdrantClient
from qdrant_client.http import models

app = FastAPI()

# Configuration
QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", 6333))
LLM_API_URL = os.getenv("LLM_API_URL", "http://localhost:8080/generate")
LLM_EMBED_URL = LLM_API_URL.replace("/generate", "/embed")
LLM_STATUS_URL = LLM_API_URL.replace("/generate", "/status")
COLLECTION_NAME = "documents"

# Initialize Qdrant client
# Handle protocol in QDRANT_HOST
if QDRANT_HOST.startswith("http"):
    qdrant_client = QdrantClient(url=QDRANT_HOST, port=QDRANT_PORT)
else:
    qdrant_client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)

# Function to get embedding from Phase 2 container
def get_embedding(text: str) -> List[float]:
    try:
        response = requests.post(LLM_EMBED_URL, json={"text": text}, timeout=10)
        if response.status_code == 200:
            return response.json().get("vector", [])
        return []
    except Exception as e:
        print(f"Embedding error: {e}")
        return []

# Create collection if it doesn't exist
try:
    qdrant_client.recreate_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=models.VectorParams(size=384, distance=models.Distance.COSINE),
    )
except Exception as e:
    print(f"Collection might already exist or error: {e}")

class ChatRequest(BaseModel):
    message: str

@app.get("/llm-status")
async def get_llm_status():
    try:
        response = requests.get(LLM_STATUS_URL, timeout=2)
        if response.status_code == 200:
            return response.json()
        return {"status": "Error", "message": f"LLM returned {response.status_code}"}
    except Exception as e:
        return {"status": "Disconnected", "message": str(e)}

@app.get("/db-preview")
async def get_db_preview():
    try:
        # Scroll to get first 10 points, INCLUDING VECTORS
        res, _ = qdrant_client.scroll(
            collection_name=COLLECTION_NAME,
            limit=10,
            with_payload=True,
            with_vectors=True
        )
        # Formatteer de output om zowel tekst als (een deel van) de vector te tonen
        preview = []
        for hit in res:
            vector_preview = hit.vector[:5] if hit.vector else []
            preview.append({
                "filename": hit.payload.get("filename"),
                "text_snippet": hit.payload.get("text", "")[:50] + "...",
                "vector_start": vector_preview,
                "vector_length": len(hit.vector) if hit.vector else 0
            })
        return preview
    except Exception:
        return []

@app.post("/empty-db")
async def empty_db():
    try:
        qdrant_client.recreate_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(size=384, distance=models.Distance.COSINE),
        )
        return {"message": "Database cleared successfully."}
    except Exception as e:
        return {"error": str(e)}

@app.get("/db-status")
async def get_db_status():
    try:
        # Check if Qdrant is alive
        collections = qdrant_client.get_collections()
        
        # Get count and file list if collection exists
        points_count = 0
        filenames = []
        try:
            collection_info = qdrant_client.get_collection(collection_name=COLLECTION_NAME)
            points_count = collection_info.points_count
            
            # Scroll to get unique filenames from payload
            res, _ = qdrant_client.scroll(
                collection_name=COLLECTION_NAME,
                limit=100,
                with_payload=True,
                with_vectors=False
            )
            filenames = sorted(list(set([hit.payload.get("filename", "unknown") for hit in res])))
        except Exception:
            pass

        return {
            "status": "Ready", 
            "collections_count": len(collections.collections),
            "points_count": points_count,
            "files": filenames
        }
    except Exception as e:
        return {"status": "Disconnected", "message": str(e)}

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    async def progress_generator():
        # Save file temporarily
        yield json.dumps({"status": "Uploading...", "progress": 0.05}) + "\n"
        temp_path = f"temp_{file.filename}"
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Read content
        with open(temp_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Generate summary
        yield json.dumps({"status": "Generating summary...", "progress": 0.1}) + "\n"
        summary_prompt = f"Document Title: {file.filename}\nContent: {content[:500]}\n\nInstruction: Write a 2-sentence summary."
        try:
            # We use a thread pool for blocking requests to keep the async generator responsive
            loop = asyncio.get_event_loop()
            summ_res = await loop.run_in_executor(None, lambda: requests.post(LLM_API_URL, json={"prompt": summary_prompt, "max_length": 100}, timeout=30))
            summary = summ_res.json().get("response", "")
            if summary.startswith(summary_prompt):
                summary = summary[len(summary_prompt):].strip()
            summary = summary.split('\n')[0].strip() 
            if not summary or len(summary) < 10:
                summary = f"This document contains details from {file.filename}."
        except Exception:
            summary = "File uploaded and processed."

        # Simple chunking
        yield json.dumps({"status": "Chunking...", "progress": 0.2}) + "\n"
        lines = [l.strip() for l in content.split('\n') if l.strip()]
        total_lines = len(lines)
        
        # Embed and upsert
        import uuid
        points = []
        for i, line in enumerate(lines):
            # Update progress every few lines or every line if small
            progress = 0.2 + (0.7 * (i / total_lines))
            yield json.dumps({"status": f"Vectorizing ({i+1}/{total_lines})...", "progress": progress}) + "\n"
            
            loop = asyncio.get_event_loop()
            vector = await loop.run_in_executor(None, lambda: get_embedding(line))
            
            if not vector:
                continue
            points.append(models.PointStruct(
                id=str(uuid.uuid4()), 
                vector=vector,
                payload={
                    "text": line, 
                    "filename": file.filename,
                    "chunk_index": i
                }
            ))
        
        yield json.dumps({"status": "Storing in Qdrant...", "progress": 0.95}) + "\n"
        qdrant_client.upsert(
            collection_name=COLLECTION_NAME,
            points=points
        )
        
        os.remove(temp_path)
        yield json.dumps({
            "status": "Complete", 
            "progress": 1.0,
            "message": f"File {file.filename} processed into {len(points)} chunks.",
            "summary": summary
        }) + "\n"

    return StreamingResponse(progress_generator(), media_type="application/x-ndjson")

@app.post("/chat")
async def chat(request: ChatRequest):
    query_vector = get_embedding(request.message)
    if not query_vector:
        return {"response": "Error: Could not generate embedding.", "context": []}

    try:
        # Search for top 3 hits
        hits = qdrant_client.query_points(
            collection_name=COLLECTION_NAME,
            query=query_vector,
            limit=3
        ).points
        
        # Expand context for each hit by getting surrounding chunks
        expanded_context_parts = []
        context_data = []
        
        for hit in hits:
            filename = hit.payload.get("filename")
            chunk_idx = hit.payload.get("chunk_index")
            
            if filename and chunk_idx is not None:
                # Find neighbors in the same file
                neighbors, _ = qdrant_client.scroll(
                    collection_name=COLLECTION_NAME,
                    scroll_filter=models.Filter(
                        must=[
                            models.FieldCondition(key="filename", match=models.MatchValue(value=filename)),
                            models.FieldCondition(key="chunk_index", range=models.Range(
                                gte=max(0, chunk_idx - 1),
                                lte=chunk_idx + 1
                            ))
                        ]
                    ),
                    limit=3,
                    with_payload=True,
                    with_vectors=False
                )
                # Sort neighbors by chunk_index to maintain order
                neighbors.sort(key=lambda x: x.payload["chunk_index"])
                combined_text = "\n".join([n.payload["text"] for n in neighbors])
                expanded_context_parts.append(combined_text)
                
                context_data.append({
                    "id": hit.id,
                    "text": combined_text, # Return combined text as the "source" for the UI
                    "filename": filename,
                    "chunk_index": chunk_idx
                })
            else:
                expanded_context_parts.append(hit.payload["text"])
                context_data.append({
                    "id": hit.id,
                    "text": hit.payload["text"],
                    "filename": filename or "unknown"
                })

    except Exception as e:
        return {"response": f"Error searching database: {str(e)}", "context": []}
    
    # Deduplicate and combine
    unique_parts = []
    seen = set()
    for part in expanded_context_parts:
        if part not in seen:
            unique_parts.append(part)
            seen.add(part)
            
    context_text = "\n---\n".join(unique_parts)
    prompt = f"""You are a friendly and helpful chatbot. Your task is to answer questions about the data in the database based on the provided context.

Guidelines:
1. Use only the provided context to answer the question.
2. If the answer is not in the database, say literally: "I'm afraid I don't have specific information about that in my database, but I'd be more than happy to help you with questions regarding the documents we have currently indexed!"
3. Always remain friendly and helpful.

Context:
{context_text}

Question: {request.message}

Answer:"""
    
    try:
        response = requests.post(LLM_API_URL, json={"prompt": prompt, "max_length": 150})
        if response.status_code == 200:
            llm_response = response.json().get("response", "Error: No response from LLM.")
            
            # Cleaning up the response:
            # 1. Handle different markers
            for marker in ["Antwoord:", "Answer:", "Vraag:", "Question:"]:
                if marker in llm_response:
                    llm_response = llm_response.split(marker)[-1].strip()
            
            # 2. Strip potential trailing garbage or repetitions
            if "---" in llm_response:
                llm_response = llm_response.split("---")[0].strip()
                
            # 3. If the model repeats the response (e.g. exactly same text twice)
            lines = [l.strip() for l in llm_response.split('\n') if l.strip()]
            if len(lines) >= 2 and lines[0] == lines[1]:
                llm_response = lines[0]
        else:
            llm_response = f"Error: LLM API status {response.status_code}"
    except Exception as e:
        llm_response = f"Error: {str(e)}"
    
    return {"response": llm_response, "context": context_data}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
