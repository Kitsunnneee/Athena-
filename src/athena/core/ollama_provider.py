"""
Ollama LLM provider implementation
"""

import aiohttp
from typing import List, AsyncIterator, Optional
import json

from .llm_interface import BaseLLMProvider, Message, LLMResponse, ModelConfig


class OllamaProvider(BaseLLMProvider):
    """Ollama provider for local LLM inference"""

    def __init__(self, base_url: str = "http://localhost:11434", timeout: int = 120):
        super().__init__(base_url, timeout)

    async def generate(
        self,
        messages: List[Message],
        config: ModelConfig,
        stream: bool = False
    ) -> LLMResponse:
        """Generate completion using Ollama"""
        url = f"{self.base_url}/api/chat"

        payload = {
            "model": config.model_name,
            "messages": [{"role": msg.role, "content": msg.content} for msg in messages],
            "stream": False,
            "options": {
                "temperature": config.temperature,
                "top_p": config.top_p,
                "top_k": config.top_k,
                "repeat_penalty": config.repeat_penalty,
            }
        }

        if config.max_tokens:
            payload["options"]["num_predict"] = config.max_tokens

        if config.stop_sequences:
            payload["options"]["stop"] = config.stop_sequences

        async with aiohttp.ClientSession() as session:
            async with session.post(
                url,
                json=payload,
                timeout=aiohttp.ClientTimeout(total=self.timeout)
            ) as response:
                if response.status != 200:
                    raise Exception(f"Ollama error: {await response.text()}")

                data = await response.json()

                return LLMResponse(
                    content=data["message"]["content"],
                    model=config.model_name,
                    provider="ollama",
                    tokens_used=data.get("eval_count"),
                    finish_reason=data.get("done_reason")
                )

    async def stream_generate(
        self,
        messages: List[Message],
        config: ModelConfig
    ) -> AsyncIterator[str]:
        """Stream completion from Ollama"""
        url = f"{self.base_url}/api/chat"

        payload = {
            "model": config.model_name,
            "messages": [{"role": msg.role, "content": msg.content} for msg in messages],
            "stream": True,
            "options": {
                "temperature": config.temperature,
                "top_p": config.top_p,
                "top_k": config.top_k,
                "repeat_penalty": config.repeat_penalty,
            }
        }

        if config.max_tokens:
            payload["options"]["num_predict"] = config.max_tokens

        async with aiohttp.ClientSession() as session:
            async with session.post(
                url,
                json=payload,
                timeout=aiohttp.ClientTimeout(total=self.timeout)
            ) as response:
                if response.status != 200:
                    raise Exception(f"Ollama error: {await response.text()}")

                async for line in response.content:
                    if line:
                        try:
                            data = json.loads(line)
                            if "message" in data and "content" in data["message"]:
                                yield data["message"]["content"]
                        except json.JSONDecodeError:
                            continue

    async def list_models(self) -> List[str]:
        """List available Ollama models"""
        url = f"{self.base_url}/api/tags"

        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                if response.status != 200:
                    raise Exception(f"Failed to list models: {await response.text()}")

                data = await response.json()
                return [model["name"] for model in data.get("models", [])]

    async def health_check(self) -> bool:
        """Check if Ollama is available"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.base_url}/api/tags",
                    timeout=aiohttp.ClientTimeout(total=5)
                ) as response:
                    return response.status == 200
        except Exception:
            return False

    async def pull_model(self, model_name: str) -> bool:
        """Pull a model from Ollama library"""
        url = f"{self.base_url}/api/pull"

        payload = {"name": model_name, "stream": False}

        async with aiohttp.ClientSession() as session:
            async with session.post(
                url,
                json=payload,
                timeout=aiohttp.ClientTimeout(total=600)  # 10 min for model download
            ) as response:
                return response.status == 200
