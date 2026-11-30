import os
import time
import requests
from pymongo import MongoClient
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

# MongoDB connection
MONGODB_URI = os.getenv("MONGODB_URI")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL")

client = MongoClient(MONGODB_URI)
db = client["llm_monitoring"]
collection = db["call_logs"]


def generate_response(prompt):
    start_time = time.time()

    log_data = {
        "prompt": prompt,
        "model": OLLAMA_MODEL,
        "timestamp": datetime.now()
    }

    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False
            },
            timeout=120
        )

        response.raise_for_status()
        result = response.json()

        latency = time.time() - start_time

        # Token tracking
        prompt_tokens = result.get("prompt_eval_count", 0)
        completion_tokens = result.get("eval_count", 0)
        total_tokens = prompt_tokens + completion_tokens

        # Store successful request
        log_data["response"] = result.get("response", "")
        log_data["latency"] = latency
        log_data["prompt_tokens"] = prompt_tokens
        log_data["completion_tokens"] = completion_tokens
        log_data["total_tokens"] = total_tokens
        log_data["status"] = "success"

        collection.insert_one(log_data)

        print("\nLLM Response:")
        print(result.get("response", ""))

        print("\n--- Monitoring Details ---")
        print("Latency:", round(latency, 2), "seconds")
        print("Prompt Tokens:", prompt_tokens)
        print("Completion Tokens:", completion_tokens)
        print("Total Tokens:", total_tokens)
        print("Status: Success")
        print("Log saved to MongoDB!")

    except Exception as e:

        latency = time.time() - start_time

        log_data["error"] = str(e)
        log_data["latency"] = latency
        log_data["status"] = "failure"

        collection.insert_one(log_data)

        print("\nError:", e)
        print("Latency:", round(latency, 2), "seconds")
        print("Status: Failure")
        print("Failure log saved to MongoDB!")


# Main program
if __name__ == "__main__":
    prompt = input("Enter your prompt: ")
    generate_response(prompt)