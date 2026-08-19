
import requests


class OllamaClient:

    def __init__(self, model="gemma2:2b"):

        self.model = model

        self.url = "http://localhost:11434/api/generate"

    def generate(self, prompt):

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False
        }

        try:

            response = requests.post(
                self.url,
                json=payload
            )

            response.raise_for_status()

            data = response.json()

            return data["response"].strip()

        except requests.exceptions.RequestException as e:

            return f"Error: {e}"

