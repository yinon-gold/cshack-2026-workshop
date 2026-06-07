from openai import OpenAI
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
from dotenv import load_dotenv
import os
import requests
import json
import base64
import time

load_dotenv()

# Set up logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


class OpenRouterClient:
    def __init__(self, model_name: str,
                 temperature: float = 0.0, 
                 openrouter_api_key: str=os.getenv('OPENROUTER_API_KEY'), 
                 openrouter_api_base: str=os.getenv('OPENROUTER_API_BASE'),
                 **kwargs):
        try:
            self.client = OpenAI(
                base_url=openrouter_api_base,
                api_key=openrouter_api_key,
            )
            self.model_name = model_name
            self.temperature = temperature
            self.kwargs = kwargs
        except Exception as e:
            logger.error(f"Failed to initialize LanguageModel: {str(e)}")
            raise
    
    def ask(self, *args, **kwargs):
        raise NotImplementedError("This method is not implemented for OpenRouterClient")

    def __call__(self, *args, **kwargs):
        try:
            return self.ask(*args, **kwargs)
        except Exception as e:
            logger.error(f"Failed to process args and kwargs: {str(e)}")
            raise


class LanguageModel(OpenRouterClient):
    def __init__(self, model_name: str,
                 temperature: float = 0.0, 
                 openrouter_api_key: str=os.getenv('OPENROUTER_API_KEY'), 
                 openrouter_api_base: str=os.getenv('OPENROUTER_API_BASE'),
                 **kwargs):
        super().__init__(model_name, temperature, openrouter_api_key, openrouter_api_base, **kwargs)

    def ask(self, prompt: str = None, temperature: float = None):
        completion = self.client.chat.completions.create(
            model=self.model_name,
            messages=[
                {
                "role": "user",
                "content": prompt
                }
            ]
        )
        return completion.choices[0].message.content
    
    def __call__(self, prompt: str):
        try:
            return self.ask(prompt)
        except Exception as e:
            logger.error(f"Failed to process prompt: {str(e)}")
            raise


class TranscriberModel:
    def __init__(self, model_name: str):
        self.model_name = model_name

    def ask(self, file: Path):
        with open(file, "rb") as f:
            completion = requests.post(
                url="https://openrouter.ai/api/v1/audio/transcriptions",
                headers={
                    "Authorization": f"Bearer {os.getenv('OPENROUTER_API_KEY')}",
                    "Content-Type": "application/json",
                },
                data=json.dumps({
                    "model": self.model_name,
                    "input_audio": {
                        "data": base64.b64encode(f.read()).decode("utf-8"),
                        "format": "ogg",
                    }
                }),
            )
            if completion.status_code != 200:
                logger.error(f"Failed to transcribe file, retrying...")
                time.sleep(1)
                return self.ask(file)
            return completion.json()["text"]
    
    def __call__(self, file: Path):
        try:
            return self.ask(file)
        except Exception as e:
            logger.error(f"Failed to process file: {str(e)}")
            raise
