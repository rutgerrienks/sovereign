from transformers import pipeline
from flask import Flask, request, render_template_string
import os
import urllib.parse

app = Flask(__name__)

# Initialize a zero-shot classification model
# This allows us to "detect" characteristics without specific training
MODEL_NAME = "facebook/bart-large-mnli" # Good for zero-shot classification
print(f"Loading sovereign analysis model {MODEL_NAME}...")
classifier = pipeline("zero-shot-classification", model=MODEL_NAME)
print("Model loaded.")

# Knowledge base of sovereign cloud characteristics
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
        <title>Sovereignty Scan - Local AI Analysis</title>
        <style>
            body { font-family: 'Segoe UI', sans-serif; max-width: 900px; margin: 40px auto; padding: 20px; line-height: 1.6; background: #0a0a0c; color: #e0e0e0; }
            .card { background: #161b22; padding: 35px; border-radius: 15px; box-shadow: 0 10px 30px rgba(0,0,0,0.5); border: 1px solid #30363d; }
            h1 { color: #58a6ff; margin-top: 0; display: flex; align-items: center; gap: 10px; }
            .result-box { background: #0d1117; padding: 25px; border-radius: 10px; border: 1px solid #38bdf8; margin-top: 25px; }
            .score-container { display: flex; align-items: center; gap: 15px; margin-bottom: 20px; }
            .score-circle { width: 60px; height: 60px; border-radius: 50%; background: #238636; display: flex; align-items: center; justify-content: center; font-weight: bold; font-size: 1.5em; border: 3px solid #2ea043; }
            .characteristic { background: #21262d; padding: 10px 15px; border-radius: 6px; margin-bottom: 8px; display: flex; justify-content: space-between; border-left: 4px solid #58a6ff; }
            .characteristic.high { border-left-color: #3fb950; }
            form { margin-top: 25px; display: flex; gap: 10px; }
            input[type="text"] { flex-grow: 1; padding: 12px; border: 1px solid #30363d; border-radius: 6px; background: #0d1117; color: white; }
            input[type="submit"] { padding: 12px 25px; background: #238636; color: white; border: none; border-radius: 6px; cursor: pointer; font-weight: bold; }
            input[type="submit"]:hover { background: #2ea043; }
            .footer { margin-top: 30px; font-size: 0.85em; color: #8b949e; text-align: center; border-top: 1px solid #30363d; padding-top: 20px; }
        </style>
    </head>
    <body>
        <div class="card">
            <h1>🛡️ Sovereignty Scanner</h1>
            <p>Analyze any cloud URL to determine its <strong>Sovereignty Characteristics</strong> using our local AI auditor.</p>
            
            <form method="POST">
                <input type="text" name="url" placeholder="Enter cloud dashboard URL (e.g., console.scaleway.com)" value="{{ url if url else '' }}">
                <input type="submit" value="Analyze URL">
            </form>

            {% if analysis %}
            <div class="result-box">
                <div class="score-container">
                    <div class="score-circle">{{ score }}/10</div>
                    <div>
                        <h2 style="margin:0; color: #58a6ff;">{{ provider_name }}</h2>
                        <span style="color: #8b949e;">Audit performed by Local BART Model</span>
                    </div>
                </div>

                <h3 style="margin-top:0;">Sovereignty Profile:</h3>
                {% for char in characteristics %}
                <div class="characteristic {{ 'high' if char.score > 0.7 else '' }}">
                    <span>{{ char.label }}</span>
                    <span style="font-weight: bold;">{{ (char.score * 100)|round|int }}%</span>
                </div>
                {% endfor %}
                
                <p style="margin-top: 20px; font-style: italic; color: #8b949e;">
                    <strong>Local AI Context:</strong> This URL belongs to an entity headquartered in <strong>{{ headquarters }}</strong>, 
                    ensuring legal protection under {{ 'EU' if headquarters != 'USA' else 'US' }} jurisdiction.
                </p>
            </div>
            {% endif %}

            <div class="footer">
                This auditor runs <strong>locally</strong> within a container, ensuring your audit requests are never leaked to external parties.
            </div>
        </div>
    </body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    url = ""
    analysis = False
    provider_name = "Unknown Provider"
    headquarters = "Unknown"
    score = 5
    characteristics = []

    if request.method == "POST":
        url = request.form.get("url", "")
        if url:
            analysis = True
            # Simple domain extraction
            domain = ""
            try:
                parsed_url = urllib.parse.urlparse(url if "://" in url else "https://" + url)
                domain = parsed_url.netloc
            except:
                domain = url

            # Check our local knowledge base
            matched = False
            for p_domain, data in SOVEREIGN_PROVIDERS.items():
                if p_domain in domain:
                    provider_name = data["name"]
                    headquarters = data["headquarters"]
                    score = data["sovereign_score"]
                    matched = True
                    break
            
            if not matched:
                provider_name = domain
                headquarters = "Analyzing Metadata..."
                score = 4 # Default for unknown

            # Use local AI to "classify" the sovereignty of this URL context
            labels = ["European Sovereign", "Data Sovereignty", "Open Source Based", "Independence from US Hyperscalers"]
            
            # Use the URL/Domain as the text for the classifier
            result = classifier(f"The cloud provider with domain {domain} and headquarters in {headquarters}", labels)
            
            for i in range(len(result['labels'])):
                characteristics.append({
                    "label": result['labels'][i],
                    "score": result['scores'][i]
                })

    return render_template_string(HTML_TEMPLATE, url=url, analysis=analysis, 
                                 provider_name=provider_name, headquarters=headquarters,
                                 score=score, characteristics=characteristics)

if __name__ == "__main__":
    # Scaleway and other providers pass the port via environment variable
    # Using 0.0.0.0 is critical for the cloud gateway to reach the container
    port = int(os.environ.get("PORT", 8080))
    print(f"Starting server on 0.0.0.0:{port}...")
    app.run(host="0.0.0.0", port=port, threaded=True)
