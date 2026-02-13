import os, json, requests
from flask import Flask, request, render_template_string

app = Flask(__name__)

# Initialize model from environment at startup
AGENT_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-pro")
print(f"DEBUG: Agent starting with model: {AGENT_MODEL}")

MODERN_CSS = """
<style>
    :root {
        --primary: #2563eb;
        --bg: #f8fafc;
        --card: #ffffff;
        --text: #1e293b;
        --border: #e2e8f0;
    }
    body { 
        font-family: 'Inter', -apple-system, sans-serif; 
        background: var(--bg); 
        color: var(--text);
        margin: 0;
        display: flex;
        align-items: center;
        justify-content: center;
        min-height: 100vh;
    }
    .card { 
        background: var(--card); 
        padding: 40px; 
        border-radius: 16px; 
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1);
        width: 100%;
        max-width: 600px;
        border: 1px solid var(--border);
    }
    h1 { 
        font-size: 24px;
        font-weight: 700;
        margin-bottom: 8px;
        color: var(--text);
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .model-tag {
        font-size: 12px;
        background: #e2e8f0;
        padding: 4px 8px;
        border-radius: 4px;
        color: #64748b;
        font-family: monospace;
        margin-bottom: 24px;
        display: inline-block;
    }
    .response-container {
        max-height: 400px;
        overflow-y: auto;
        background: #f1f5f9; 
        padding: 20px; 
        border-radius: 12px; 
        border-left: 4px solid var(--primary); 
        margin: 24px 0;
        font-size: 16px;
        line-height: 1.6;
    }
    .response-text {
        white-space: pre-wrap;
        word-wrap: break-word;
    }
    .loading-indicator {
        display: none;
        color: var(--primary);
        font-weight: 600;
        margin-bottom: 16px;
        align-items: center;
        gap: 8px;
    }
    .loading-indicator.active {
        display: flex;
    }
    form { display: flex; gap: 12px; }
    input[type="text"] { 
        flex: 1;
        padding: 12px 16px; 
        border: 1px solid var(--border); 
        border-radius: 8px; 
        font-size: 15px;
        outline: none;
        transition: border-color 0.2s;
    }
    input[type="text"]:focus { border-color: var(--primary); }
    input[type="text"]:disabled { background: #f1f5f9; cursor: not-allowed; }
    input[type="submit"] { 
        padding: 12px 24px; 
        background: var(--primary); 
        color: white; 
        border: none; 
        border-radius: 8px; 
        font-weight: 600;
        cursor: pointer; 
        transition: opacity 0.2s;
    }
    input[type="submit"]:hover { opacity: 0.9; }
    input[type="submit"]:disabled { opacity: 0.5; cursor: not-allowed; }

    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.5; }
        100% { opacity: 1; }
    }
    .pulse { animation: pulse 1.5s infinite; }
</style>
"""

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
    <head>
        <title>Sovereign AI Agent</title>
        <link rel="stylesheet" href="https://rsms.me/inter/inter.css">
        {{ css | safe }}
    </head>
    <body>
        <div class="card">
            <h1>🤖 Sovereign AI Agent</h1>
            <div class="model-tag">Model: {{ model }}</div>
            
            <div id="loading" class="loading-indicator">
                <span class="pulse">⚙️ Calling {{ model }}...</span>
            </div>

            {% if answer %}
            <div id="response" class="response-container">
                <div class="response-text">{{ answer }}</div>
            </div>
            {% else %}
            <p id="placeholder">Stel een vraag om te beginnen.</p>
            {% endif %}

            <form id="askForm" method="GET">
                <input type="text" id="promptInput" name="prompt" placeholder="Ask a question..." required value="{{ last_prompt }}">
                <input type="submit" id="submitBtn" value="Ask">
            </form>
        </div>

        <script>
            const form = document.getElementById("askForm");
            const btn = document.getElementById("submitBtn");
            const input = document.getElementById("promptInput");
            const loading = document.getElementById("loading");
            const placeholder = document.getElementById("placeholder");
            const responseBox = document.getElementById("response");

            // Allow form submission but show loading state
            form.onsubmit = function() {
                // Show loading state immediately
                btn.value = "Asking...";
                btn.disabled = true;
                input.readOnly = true; // Use readOnly so value is still sent
                loading.classList.add("active");
                
                if (placeholder) placeholder.style.display = "none";
                if (responseBox) responseBox.style.opacity = "0.3";
                
                // Allow form submission to proceed naturally
                return true; 
            };
        </script>
    </body>
</html>
"""

@app.route("/")
def index():
    prompt = request.args.get("prompt")
    answer = None
    
    if prompt:
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            answer = "Error: GEMINI_API_KEY not found in environment."
        else:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{AGENT_MODEL}:generateContent?key={api_key}"
            print(f"DEBUG: Calling Gemini API for prompt: {prompt[:30]}...")
            
            try:
                data = {"contents": [{"parts": [{"text": prompt}]}]}
                response = requests.post(url, headers={
                    "Content-Type": "application/json"
                }, json=data)
                response.raise_for_status() # Raise an exception for HTTP errors
                
                res = response.json()
                # Check for the new response structure
                if "candidates" in res and res["candidates"]:
                    first_candidate = res["candidates"][0]
                    if "content" in first_candidate and "parts" in first_candidate["content"] and first_candidate["content"]["parts"]:
                        answer = first_candidate["content"]["parts"][0].get("text", "")
                        print(f"DEBUG: Received content from Gemini: {answer}")
                    else:
                        answer = f"Gemini Error: Malformed response. {json.dumps(res, indent=2)}"
                        print(f"ERROR: {answer}")
                else:
                    answer = f"Gemini Error (No candidates): {json.dumps(res, indent=2)}"
                    print(f"ERROR: {answer}")
            except requests.exceptions.HTTPError as e:
                answer = f"API Error {e.response.status_code}: {e.response.text}"
                print(f"ERROR: {answer}")
            except Exception as e:
                answer = f"Unexpected Error: {str(e)}"
                print(f"ERROR: {answer}")

    return render_template_string(HTML_TEMPLATE, answer=answer, css=MODERN_CSS, model=AGENT_MODEL, last_prompt=prompt or "")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
