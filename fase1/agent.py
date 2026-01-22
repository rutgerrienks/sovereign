import os, json, urllib.request

def get_llm_response(event, context):
    # Extracts prompt from query parameters or body (for browser support)
    query_params = event.get('queryStringParameters', {})
    prompt = query_params.get('prompt', 'Tell me something interesting about the sovereign cloud.')

    api_key = os.environ.get("GEMINI_API_KEY")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash-exp:generateContent?key={api_key}"
    
    try:
        # AI Call
        data = {"contents": [{"parts": [{"text": prompt}]}]}
        req = urllib.request.Request(url, data=json.dumps(data).encode(), headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req) as response:
            res = json.loads(response.read().decode())
            answer = res['candidates'][0]['content']['parts'][0]['text']
    except Exception as e:
        answer = f"Error: {str(e)}"

    # HTML output
    html = f"""
    <html>
        <head>
            <title>Sovereign AI Agent</title>
            <style>
                body {{ font-family: sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; line-height: 1.6; background: #f4f4f9; }}
                .card {{ background: white; padding: 30px; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
                h1 {{ color: #333; }}
                .response {{ background: #eef; padding: 15px; border-left: 5px solid #3366ff; margin-top: 20px; white-space: pre-wrap; }}
                form {{ margin-top: 20px; }}
                input[type="text"] {{ width: 70%; padding: 10px; border: 1px solid #ccc; border-radius: 5px; }}
                input[type="submit"] {{ padding: 10px 20px; background: #3366ff; color: white; border: none; border-radius: 5px; cursor: pointer; }}
            </style>
        </head>
        <body>
            <div class="card">
                <h1>🤖 Sovereign AI Agent</h1>
                <div class="response">{answer}</div>
                <form method="GET">
                    <input type="text" name="prompt" placeholder="Ask a new question...">
                    <input type="submit" value="Ask the AI">
                </form>
            </div>
        </body>
    </html>
    """
    return {"body": html, "statusCode": 200, "headers": {"Content-Type": "text/html"}}
