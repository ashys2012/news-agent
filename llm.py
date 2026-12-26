#llm.py
import requests

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "gemma4:latest"

def ask_llm(messages):
    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "stream": False
    }
    response = requests.post(OLLAMA_URL, json=payload)
    data = response.json()
    return data["message"]["content"]


# Quick test
if __name__ == "__main__":
    messages = [
        {"role": "user", "content": "Say hello in one sentence."}
    ]
    reply = ask_llm(messages)
    print("LLM says:", reply)