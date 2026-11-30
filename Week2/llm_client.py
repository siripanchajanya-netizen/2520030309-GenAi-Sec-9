
from abc import ABC, abstractmethod
from google import genai
import requests
import time


# Common interface
class LLMProvider(ABC):

    @abstractmethod
    def generate(self, prompt):
        pass


# Gemini cloud provider
class GeminiProvider(LLMProvider):

    def __init__(self, api_key):
        self.client = genai.Client(api_key=api_key)

    def generate(self, prompt):

        max_retries = 3

        for attempt in range(max_retries):

            try:
                print("Connecting to Gemini...")

                response = self.client.models.generate_content(
                    model="gemini-3.8-flash",
                    contents=prompt
                )

                return response.text

            except Exception as e:

                if "503" in str(e) and attempt < max_retries - 1:

                    wait_time = 2 ** (attempt + 1)

                    print("Gemini server is busy.")
                    print(f"Retrying in {wait_time} seconds...")

                    time.sleep(wait_time)

                else:
                    raise


# Ollama local provider
class OllamaProvider(LLMProvider):

    def __init__(self, model="llama3.2"):
        self.model = model
        self.url = "http://localhost:11434/api/generate"

    def generate(self, prompt):

        response = requests.post(
            self.url,
            json={
                "model": self.model,
                "prompt": prompt,
                "stream": False
            },
            timeout=120
        )

        response.raise_for_status()

        return response.json()["response"]


# Common client
class LLMClient:

    def __init__(self, provider):
        self.provider = provider

    def generate(self, prompt):
        return self.provider.generate(prompt)
