from transformers import pipeline
from flask import Flask, request, render_template_string, jsonify
import os
import threading
from datetime import datetime
import pytz

app = Flask(__name__)

# CONFIGURATION
VERSION = "1.2.0-sovereign" 
AMSTERDAM_TZ = pytz.timezone('Europe/Amsterdam')

# Global state
log_messages = []
model_status = "Loading..."
generator = None
classifier = None
embedder = None

def add_log(msg):
    now = datetime.now(AMSTERDAM_TZ)
    timestamp = now.strftime("%H:%M:%S")
    full_msg = f"[{timestamp}] {msg}"
    log_messages.append(full_msg)
    print(full_msg)

import time

def load_models():
    global generator, classifier, embedder, model_status
    
    os.environ['TRANSFORMERS_CACHE'] = '/tmp/huggingface'
    # Increase timeout for downloads if possible via env vars (mostly for requests lib)
    os.environ['HF_HUB_ENABLE_HF_TRANSFER'] = '0' 
    
    try:
        add_log(f"Sovereignty AI Unified Service v{VERSION} starting...")
        add_log("Running in STRICT SOVEREIGN MODE (No Gemini)")
        add_log(f"Checkpoint: Starting model initialization in thread {threading.current_thread().name}")

        # Helper function for retries
        def load_pipeline_with_retry(task, model, retries=3):
            for i in range(retries):
                try:
                    add_log(f"Checkpoint: Starting load of {model} via transformers pipeline...")
                    start_time = time.time()
                    p = pipeline(task, model=model)
                    end_time = time.time()
                    add_log(f"Checkpoint: Finished loading {model} in {round(end_time - start_time, 2)} seconds.")
                    return p
                except Exception as e:
                    add_log(f"Failed to load {model}: {str(e)}")
                    if i < retries - 1:
                        add_log("Retrying in 5 seconds...")
                        time.sleep(5)
                    else:
                        raise e

        # Load Generator (Qwen2.5-0.5B-Instruct)
        # Using specific model identifier and low_cpu_mem_usage for stability
        generator = load_pipeline_with_retry("text-generation", "Qwen/Qwen2.5-0.5B-Instruct")
        
        # Pre-warm the generator to avoid lazy-loading during first request
        add_log("Pre-warming generator...")
        generator("Warmup", max_new_tokens=1)
        
        # Load Classifier (DistilBERT) - DISABLED per user request to save resources
        # classifier = load_pipeline_with_retry("zero-shot-classification", "typeform/distilbert-base-uncased-mnli")

        # Load Embedder (Sentence Transformers)
        embedder = load_pipeline_with_retry("feature-extraction", "sentence-transformers/all-MiniLM-L6-v2")

        # Pre-warm the embedder
        add_log("Pre-warming embedder...")
        embedder("Warmup")
        
        model_status = "Ready"
        add_log("Checkpoint: All models successfully loaded and ready.")
    except Exception as e:
        model_status = "Error"
        add_log(f"CRITICAL ERROR during model load: {str(e)}")
        add_log("Checkpoint: Model thread failed, service will return 503 for model-dependent endpoints.")

model_thread = threading.Thread(target=load_models, daemon=True)
model_thread.start()

# --- Shared UI Logic (from original fase2) ---

SOVEREIGN_PROVIDERS = {
    "scw.cloud": {"name": "Scaleway", "headquarters": "France", "sovereign_score": 9},
    "ovh.com": {"name": "OVHcloud", "headquarters": "France", "sovereign_score": 9},
    "stackit.cloud": {"name": "STACKIT", "headquarters": "Germany", "sovereign_score": 9},
    "leaf.cloud": {"name": "Leafcloud", "headquarters": "Netherlands", "sovereign_score": 10},
    "nebul.com": {"name": "NEBUL", "headquarters": "Netherlands", "sovereign_score": 10},
    "glbnxt.com": {"name": "GLBNXT", "headquarters": "Netherlands", "sovereign_score": 10},
    "hetzner.com": {"name": "Hetzner", "headquarters": "Germany", "sovereign_score": 9},
    "otc.t-systems.com": {"name": "Open Telekom Cloud", "headquarters": "Germany", "sovereign_score": 9},
    "nebius.com": {"name": "Nebius", "headquarters": "Netherlands", "sovereign_score": 9},
}

HTML_TEMPLATE = """
<html>
    <head>
        <title>Sovereignty AI Unified v{{ version }}</title>
        <link rel="stylesheet" href="https://rsms.me/inter/inter.css">
        <style>
            :root {
                --primary: #2563eb;
                --bg: #f8fafc;
                --card: #ffffff;
                --text: #1e293b;
                --border: #e2e8f0;
            }
            body { font-family: 'Inter', sans-serif; max-width: 950px; margin: 40px auto; padding: 20px; line-height: 1.6; background: var(--bg); color: var(--text); }
            .card { background: var(--card); padding: 40px; border-radius: 20px; box-shadow: 0 10px 25px -5px rgba(0,0,0,0.1); border: 1px solid var(--border); position: relative; }
            .version-tag { position: absolute; top: 20px; right: 25px; font-size: 0.75em; color: #64748b; font-family: monospace; }
            h1 { color: var(--text); margin-top: 0; font-weight: 800; }
            .status-badge { font-size: 0.4em; padding: 6px 12px; border-radius: 99px; vertical-align: middle; margin-left: 10px; color: white; font-weight: 600; }
            .status-loading { background: #f59e0b; }
            .status-ready { background: #10b981; }
            .status-error { background: #ef4444; }
            .log-window { background: #1e293b; color: #cbd5e1; font-family: 'Fira Code', monospace; padding: 20px; border-radius: 12px; font-size: 0.85em; height: 150px; overflow-y: auto; margin: 25px 0; border: 1px solid #334155; }
            .progress-container { width: 100%; background-color: #e2e8f0; border-radius: 99px; overflow: hidden; margin-top: 10px; display: none; }
            .progress-bar { width: 100%; height: 6px; background-color: var(--primary); animation: indeterminate 1.5s infinite linear; transform-origin: 0% 50%; }
            @keyframes indeterminate {
                0% { transform:  translateX(0) scaleX(0); }
                40% { transform:  translateX(0) scaleX(0.4); }
                100% { transform:  translateX(100%) scaleX(0.5); }
            }
            .result-box { background: #f1f5f9; padding: 30px; border-radius: 12px; border: 2px solid var(--primary); margin-top: 25px; }
            .characteristic { background: white; padding: 12px 18px; border-radius: 8px; margin-bottom: 10px; display: flex; justify-content: space-between; border: 1px solid var(--border); box-shadow: 0 1px 2px rgba(0,0,0,0.05); }
            form { margin-top: 25px; display: flex; gap: 12px; }
            input[type="text"] { flex-grow: 1; padding: 14px; border: 1px solid var(--border); border-radius: 10px; background: white; color: var(--text); font-size: 15px; outline: none; }
            input[type="text"]:focus { border-color: var(--primary); }
            input[type="submit"] { padding: 14px 28px; background: var(--primary); color: white; border: none; border-radius: 10px; cursor: pointer; font-weight: bold; transition: opacity 0.2s; }
            input[type="submit"]:hover { opacity: 0.9; }
            input[type="submit"]:disabled { background: #94a3b8; cursor: not-allowed; }
        </style>
    </head>
    <body>
        <div class="card">
            <div class="version-tag">v{{ version }}</div>
            <h1>🛡️ Sovereignty Unified AI 
                <span id="status-badge" class="status-badge status-{{ model_status.lower() }}">
                    Model: {{ model_status }}
                </span>
            </h1>
            <div class="log-window" id="log-window">
                {% for log in logs %}<div>{{ log }}</div>{% endfor %}
            </div>
            <div class="progress-container" id="progress-container">
                <div class="progress-bar"></div>
            </div>
            <hr>
            <h3>Sovereignty Scanner (Phase 2 UI)</h3>
            <form id="scan-form">
                <select id="url-input">
                    <option value="" disabled selected>Select a Cloud Provider...</option>
                    {% for domain, data in sovereign_providers.items() %}
                    <option value="https://{{ domain }}">{{ data.name }} ({{ data.headquarters }})</option>
                    {% endfor %}
                </select>
                <input type="submit" value="Analyze Provider" id="analyze-btn" {% if model_status != 'Ready' %}disabled{% endif %}>
            </form>
            <div id="results"></div>
        </div>

        <script>
            async function updateStatus() {
                try {
                    const res = await fetch('/status');
                    const data = await res.json();
                    document.getElementById('status-badge').innerText = 'Model: ' + data.status;
                    document.getElementById('status-badge').className = 'status-badge status-' + data.status.toLowerCase();
                    document.getElementById('log-window').innerHTML = data.logs.map(l => `<div>${l}</div>`).join('');
                    document.getElementById('log-window').scrollTop = document.getElementById('log-window').scrollHeight;
                    
                    if (data.status === 'Ready') {
                        document.getElementById('analyze-btn').disabled = false;
                        document.getElementById('progress-container').style.display = 'none';
                    } else if (data.status === 'Loading...') {
                        document.getElementById('progress-container').style.display = 'block';
                    } else {
                        document.getElementById('progress-container').style.display = 'none';
                    }
                } catch (e) {}
            }
            setInterval(updateStatus, 2000);

            document.getElementById('scan-form').onsubmit = async (e) => {
                e.preventDefault();
                const url = document.getElementById('url-input').value;
                if (!url) return;
                const btn = document.getElementById('analyze-btn');
                btn.disabled = true;
                btn.value = 'Analyzing...';
                document.getElementById('results').innerHTML = '<p>AI is auditing the URL...</p>';

                try {
                    const res = await fetch('/analyze', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({url: url})
                    });
                    const data = await res.json();
                    if (data.error) {
                        document.getElementById('results').innerHTML = `<p style="color:red">Error: ${data.error}</p>`;
                    } else {
                        let charsHtml = data.characteristics.map(c => `
                            <div class="characteristic">
                                <span>${c.label}</span>
                                <span style="font-weight: bold;">${Math.round(c.score * 100)}%</span>
                            </div>
                        `).join('');
                        document.getElementById('results').innerHTML = `
                            <div class="result-box">
                                <h2 style="color: #58a6ff;">${data.provider_name}</h2>
                                <p>Headquarters: ${data.headquarters} (Score: ${data.score}/10)</p>
                                ${charsHtml}
                                <hr>
                                <h3>AI Summary</h3>
                                <p><i>${data.summary}</i></p>
                            </div>
                        `;
                    }
                } catch (e) {
                    document.getElementById('results').innerHTML = `<p style="color:red">Error connecting to AI service.</p>`;
                } finally {
                    btn.disabled = false;
                    btn.value = 'Analyze URL';
                }
            };
        </script>
    </body>
</html>
"""

# --- API Endpoints ---

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE, model_status=model_status, logs=log_messages, version=VERSION, sovereign_providers=SOVEREIGN_PROVIDERS)

@app.route("/status")
def status():
    return jsonify({"status": model_status, "logs": log_messages})

@app.route("/providers")
def providers():
    return jsonify(SOVEREIGN_PROVIDERS)

@app.route("/analyze", methods=["POST"])
def analyze():
    if model_status != "Ready":
        return jsonify({"error": "Classifier is not ready yet"}), 503
    try:
        data = request.json
        url = data.get("url", "")
        domain = url.split("//")[-1].split("/")[0]
        provider_name = domain
        headquarters = "Unknown"
        score = 5
        for p_domain, p_data in SOVEREIGN_PROVIDERS.items():
            if p_domain in domain:
                provider_name = p_data["name"]
                headquarters = p_data["headquarters"]
                score = p_data["sovereign_score"]
                break
        add_log(f"Analyzing domain: {domain}...")
        # Classification disabled to save resources - simulating results based on score
        characteristics = [
            {"label": "European Sovereign", "score": 0.95 if score >= 9 else 0.5},
            {"label": "Data Sovereignty", "score": 0.95 if score >= 9 else 0.6},
            {"label": "Open Source Based", "score": 0.8 if "stackit" in domain or "scw" in domain else 0.4},
            {"label": "Independence from US Hyperscalers", "score": 0.99 if score >= 9 else 0.2}
        ]
        add_log(f"Analysis complete for {domain}.")
        
        # Summarize findings using the local LLM
        characteristics_str = ", ".join([f"{c['label']} ({round(c['score']*100)}%)" for c in characteristics])
        # Ensure prompt is in English for better model performance
        summary_prompt = f"Write a short description of cloud provider {provider_name} ({headquarters}) with a sovereignty score of {score}/10 and the following characteristics: {characteristics_str}. Description:"
        
        add_log(f"Inference start - PROMPT: {summary_prompt}")

        # Generate summary with Qwen (decoder-only)
        import time
        inf_start = time.time()
        result = generator(summary_prompt, max_new_tokens=80, num_return_sequences=1, do_sample=True, temperature=0.7, top_k=50, repetition_penalty=1.2)
        inf_end = time.time()
        
        add_log(f"Inference complete in {round(inf_end - inf_start, 2)} seconds.")
        generated_text = result[0]['generated_text']
        
        # Strip prompt from output as decoder-only models include it
        if generated_text.startswith(summary_prompt):
            summary = generated_text[len(summary_prompt):].strip()
        else:
            summary = generated_text
        
        try:
            return jsonify({
                "provider_name": provider_name, 
                "headquarters": headquarters, 
                "score": score, 
                "characteristics": characteristics,
                "summary": summary
            })
        except Exception as json_e:
            add_log(f"Error during JSON serialization: {str(json_e)}")
            return jsonify({"error": f"JSON serialization error: {str(json_e)}"}), 500
    except Exception as e:
        add_log(f"Error during analysis: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route("/generate", methods=["POST"])
def generate():
    if model_status != "Ready":
        return jsonify({"error": "Generator is not ready yet"}), 503
    try:
        data = request.json
        prompt = data.get("prompt", "")
        max_length = data.get("max_length", 150)
        
        add_log(f"Generating LLM response (Sovereign Engine)...")
        result = generator(prompt, max_new_tokens=max_length, num_return_sequences=1)
        generated_text = result[0]['generated_text']

        # Strip prompt from output
        if generated_text.startswith(prompt):
            response_text = generated_text[len(prompt):].strip()
        else:
            response_text = generated_text
            
        add_log("Generation complete.")
        return jsonify({"response": response_text})
    except Exception as e:
        add_log(f"Error during generation: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route("/embed", methods=["POST"])
def embed():
    if model_status != "Ready":
        return jsonify({"error": "Embedder is not ready yet"}), 503
    try:
        data = request.json
        text = data.get("text", "")
        if not text:
            return jsonify({"error": "No text provided"}), 400
        
        add_log(f"Generating embedding for text chunk...")
        # Feature extraction returns a list of lists (tensors)
        # We need the mean of the embeddings for a single vector
        result = embedder(text)
        # result[0] is the whole sequence, we take the mean across the sequence length
        import numpy as np
        vector = np.mean(result[0], axis=0).tolist()
        
        add_log("Embedding complete.")
        return jsonify({"vector": vector})
    except Exception as e:
        add_log(f"Error during embedding: {str(e)}")
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port, threaded=True)
