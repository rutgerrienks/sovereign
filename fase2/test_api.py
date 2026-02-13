import requests
import json
import sys

def test_llm_api(prompt):
    url = "http://localhost:8080/generate"
    payload = {
        "prompt": prompt,
        "max_length": 100
    }
    headers = {
        "Content-Type": "application/json"
    }

    print(f"--- Sending Prompt to Sovereign AI ---")
    print(f"Prompt: {prompt}")
    print("---------------------------------------")
    
    try:
        response = requests.post(url, data=json.dumps(payload), headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            print("Response from LLM:")
            print(result.get("response", "No response field found"))
        elif response.status_code == 503:
            print("Error: Model is still loading. Please wait a moment and try again.")
        else:
            print(f"Error: Received status code {response.status_code}")
            print(response.text)
            
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to the service. Is the Docker container running on port 8080?")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        user_prompt = " ".join(sys.argv[1:])
    else:
        user_prompt = "What is digital sovereignty?"
    
    test_llm_api(user_prompt)
