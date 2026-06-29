"""LLM Client Wrapper for local execution and API integration.

Provides helper methods to interact with local Ollama endpoints and external APIs
using the OpenAI-compatible SDK format.
"""

import os
import yaml
import time
from typing import Dict, Any, Optional
from openai import OpenAI


def load_config(config_path: str = "configs/config.yaml") -> Dict[str, Any]:
    """Loads settings from config.yaml."""
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    except Exception as e:
        # Return fallback configuration if file cannot be loaded
        return {
            "llm": {
                "api_base": "http://localhost:11434/v1",
                "api_key": "ollama",
                "primary_model": "qwen2.5-coder:7b-instruct",
                "temperature": 0.0,
                "top_p": 1.0,
                "max_tokens": 2048
            }
        }


class ModelClient:
    """Wrapper class around the OpenAI client interface for model generation."""

    def __init__(self, config_path: str = "configs/config.yaml") -> None:
        self.config = load_config(config_path)
        llm_config = self.config.get("llm", {})
        
        self.client = OpenAI(
            base_url=llm_config.get("api_base", "http://localhost:11434/v1"),
            api_key=llm_config.get("api_key", "ollama")
        )
        self.default_model = llm_config.get("primary_model", "qwen2.5-coder:7b-instruct")
        self.temperature = llm_config.get("temperature", 0.0)
        self.top_p = llm_config.get("top_p", 1.0)
        self.max_tokens = llm_config.get("max_tokens", 2048)

    def generate_response(
        self, 
        prompt: str, 
        system_prompt: Optional[str] = None, 
        model: Optional[str] = None,
        max_retries: int = 5,
        backoff_factor: float = 2.0
    ) -> str:
        """Call the LLM with backoff support for connection errors or rate limits."""
        model_name = model or self.default_model
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        retries = 0
        while retries < max_retries:
            try:
                response = self.client.chat.completions.create(
                    model=model_name,
                    messages=messages,
                    temperature=self.temperature,
                    top_p=self.top_p,
                    max_tokens=self.max_tokens
                )
                if response.choices and len(response.choices) > 0:
                    content = response.choices[0].message.content
                    return content if content else ""
                raise ValueError("Received empty choices response from LLM.")
            except Exception as e:
                retries += 1
                if retries >= max_retries:
                    raise RuntimeError(f"Failed to generate response after {max_retries} attempts: {e}")
                wait_time = backoff_factor ** retries
                time.sleep(wait_time)
        
        return ""
