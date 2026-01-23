from transformers import pipeline
from flask import Flask, request, render_template_string, jsonify
import os
import urllib.parse
import threading
import sys
import time
from datetime import datetime
import pytz

app = Flask(__name__)

# CONFIGURATION
VERSION = "1.0.2" # Optimized for lower CPU
AMSTERDAM_TZ = pytz.timezone('Europe/Amsterdam')

# Global state
log_messages = []
model_status = "Loading..."
classifier = None

def add_log(msg):
    now = datetime.now(AMSTERDAM_TZ)
    timestamp = now.strftime("%H:%M:%S")
    full_msg = f"[{timestamp}] {msg}"
    log_messages.append(full_msg)
    print(full_msg)

def load_model():
    global classifier, model_status
    try:
        add_log(f"Sovereignty Scanner v{VERSION} starting...")
        add_log("Starting model initialization...")
        
        # Using a smaller model for better performance on 500mVCPU
        MODEL_NAME = "typeform/distilbert-base-uncased-mnli" 
        add_log(f"Loading optimized model: {MODEL_NAME}...")
        
        os.environ['TRANSFORMERS_CACHE'] = '/tmp/huggingface'
        
        # Load model with low_cpu_mem_usage if available
        classifier = pipeline("zero-shot-classification", model=MODEL_NAME)
        
        model_status = "Ready"
        add_log("Model successfully loaded and ready for inference.")
    except Exception as e:
        model_status = "Error"
        add_log(f"CRITICAL ERROR during model load: {str(e)}")

model_thread = threading.Thread(target=load_model, daemon=True)
model_thread.start()

SOVEREIGN_PROVIDERS = {
    "scw.cloud": {"name": "Scaleway", "headquarters": "France", "sovereign_score": 9},
    "ovh.com": {"name": "OVHcloud", "headquarters": "France", "sovereign_score": 9},
    "stackit.cloud": {"name": "STACKIT", "headquarters": "Germany", "sovereign_score": 9},
    "leaf.cloud": {"name": "Leafcloud", "headquarters": "Netherlands", "sovereign_score": 10},
    "nebul.com": {"name": "NEBUL", "headquarters": "Netherlands", "sovereign_score": 10},
    "glbnxt.com": {"name": "GLBNXT", "headquarters": "Netherlands", "sovereign_score": 10},
}

HTML_TEMPLATE = """
<html>
    <head>
        <title>Sovereignty Scan v{{ version }}</title>
        <style>
            body { font-family: 'Segoe UI', sans-serif; max-width: 950px; margin: 40px auto; padding: 20px; line-height: 1.6; background: #0a0a0c; color: #e0e0e0; }
            .card { background: #161b22; padding: 35px; border-radius: 15px; box-shadow: 0 10px 30px rgba(0,0,0,0.5); border: 1px solid #30363d; position: relative; }
            .version-tag { position: absolute; top: 15px; right: 20px; font-size: 0.75em; color: #484f58; font-family: monospace; }
            h1 { color: #58a6ff; margin-top: 0; }
            .status-badge { font-size: 0.4em; padding: 4px 8px; border-radius: 4px; vertical-align: middle; margin-left: 10px; }
            .status-loading { background: #9e6a03; }
            .status-ready { background: #238636; }
            .status-error { background: #da3633; }
            .log-window { background: #010409; color: #7ee787; font-family: monospace; padding: 15px; border-radius: 8px; font-size: 0.85em; height: 150px; overflow-y: auto; margin: 20px 0; border: 1px solid #30363d; }
            .result-box { background: #0d1117; padding: 25px; border-radius: 10px; border: 1px solid #38bdf8; margin-top: 25px; }
            .characteristic { background: #21262d; padding: 10px 15px; border-radius: 6px; margin-bottom: 8px; display: flex; justify-content: space-between; border-left: 4px solid #58a6ff; }
            form { margin-top: 25px; display: flex; gap: 10px; }
            input[type="text"] { flex-grow: 1; padding: 12px; border: 1px solid #30363d; border-radius: 6px; background: #0d1117; color: white; }
            input[type="submit"] { padding: 12px 25px; background: #238636; color: white; border: none; border-radius: 6px; cursor: pointer; font-weight: bold; }
            input[type="submit"]:disabled { background: #30363d; cursor: not-allowed; opacity: 0.5; }
        </style>
    </head>
    <body>
        <div class="card">
            <div class="version-tag">v{{ version }}</div>
            <h1>🛡️ Sovereignty Scanner 
                <span id="status-badge" class="status-badge status-{{ model_status.lower() }}">
                    Model: {{ model_status }}
                </span>
            </h1>
            <div class="log-window" id="log-window">
                {% for log in logs %}<div>{{ log }}</div>{% endfor %}
            </div>
            <form id="scan-form">
                <input type="text" id="url-input" placeholder="Enter cloud dashboard URL..." value="{{ url if url else '' }}">
                <input type="submit" value="Analyze URL" id="analyze-btn" {% if model_status != 'Ready' %}disabled{% endif %}>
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
                    if (data.status === 'Ready') document.getElementById('analyze-btn').disabled = false;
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
                document.getElementById('results').innerHTML = '<p>AI is auditing the URL (this may take up to 30s)...</p>';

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
                            </div>
                        `;
                    }
                } catch (e) {
                    document.getElementById('results').innerHTML = `<p style="color:red">Timeout or Connection Error. Try again in a few seconds.</p>`;
                } finally {
                    btn.disabled = false;
                    btn.value = 'Analyze URL';
                }
            };
        </script>
    </body>
</html>
"""

@app.route("/status")
def status():
    return jsonify({"status": model_status, "logs": log_messages})

@app.route("/analyze", methods=["POST"])
def analyze():
    if model_status != "Ready":
        return jsonify({"error": "Model is not ready yet"}), 503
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
        labels = ["European Sovereign", "Data Sovereignty", "Open Source Based", "Independence from US Hyperscalers"]
        # Reduced complexity for lower CPU environments
        result = classifier(f"Domain {domain} from {headquarters}", labels)
        characteristics = []
        for i in range(len(result['labels'])):
            characteristics.append({"label": result['labels'][i], "score": result['scores'][i]})
        add_log(f"Analysis complete for {domain}.")
        return jsonify({"provider_name": provider_name, "headquarters": headquarters, "score": score, "characteristics": characteristics})
    except Exception as e:
        add_log(f"Error during analysis: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route("/", methods=["GET"])
def index():
    return render_template_string(HTML_TEMPLATE, model_status=model_status, logs=log_messages, version=VERSION)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port, threaded=True)
