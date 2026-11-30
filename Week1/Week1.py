
import os
from dotenv import load_dotenv
from groq import Groq

# Load environment variables
load_dotenv()

# Get Groq API key
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    print("Groq API key not found!")
    exit()

print("API key loaded successfully!")

# Create Groq client
client = Groq(api_key=api_key)

print("Connecting to Groq...")

try:
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "user",
                "content": "What is Artificial Intelligence? Explain in simple words."
            }
        ],
        temperature=0.7,
        max_completion_tokens=500
    )

    print("\nGroq Response:")
    print(response.choices[0].message.content)

except Exception as e:
    print("\nAPI ERROR:")
    print(type(e).__name__)
    print(e)

print("\nProgram completed.")
