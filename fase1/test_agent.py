import json

def get_llm_response(event, context):
    return {
        "body": json.dumps({"response": "Hello from a clean test agent! DNS and Handler are working."}),
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"}
    }
