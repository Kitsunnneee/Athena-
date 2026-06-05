"""
LMStudio LLM provider implementation
"""

import aiohttp
from typing import List, AsyncIterator, Optional
import json

from .llm_interface import BaseLLMProvider, Message, LLMResponse, ModelConfig


class LMStudioProvider(BaseLLMProvider):
    """LMStudio provider for local LLM inference"""

    def __init__(self, base_url: str = "http://localhost:1234", timeout: int = 120):
        """
        Initialize LMStudio provider.

        Args:
            base_url: LMStudio server URL (default: http://localhost:1234)
            timeout: Request timeout in seconds
        """
        super().__init__(base_url, timeout)

    async def generate(
        self,
        messages: List[Message],
        config: ModelConfig,
        stream: bool = False
    ) -> LLMResponse:
        """
        Generate completion using LMStudio's OpenAI-compatible API.

        LMStudio exposes an OpenAI-compatible endpoint at /v1/chat/completions
        """
        url = f"{self.base_url}/v1/chat/completions"

        payload = {
            "model": config.model_name,
            "messages": [{"role": msg.role, "content": msg.content} for msg in messages],
            "temperature": config.temperature,
            "max_tokens": config.max_tokens,
            "top_p": config.top_p,
            "stream": False,
        }

        if config.stop_sequences:
            payload["stop"] = config.stop_sequences

        async with aiohttp.ClientSession() as session:
            async with session.post(
                url,
                json=payload,
                timeout=aiohttp.ClientTimeout(total=self.timeout)
            ) as response:
                if response.status != 200:
                    error_text = await response.text()
                    raise Exception(f"LMStudio error: {error_text}")

                data = await response.json()

                # Extract content from OpenAI-style response
                content = data["choices"][0]["message"]["content"]
                tokens_used = data.get("usage", {}).get("total_tokens")
                finish_reason = data["choices"][0].get("finish_reason")

                return LLMResponse(
                    content=content,
                    model=config.model_name,
                    provider="lmstudio",
                    tokens_used=tokens_used,
                    finish_reason=finish_reason
                )

    async def stream_generate(
        self,
        messages: List[Message],
        config: ModelConfig
    ) -> AsyncIterator[str]:
        """Stream completion from LMStudio"""
        url = f"{self.base_url}/v1/chat/completions"

        payload = {
            "model": config.model_name,
            "messages": [{"role": msg.role, "content": msg.content} for msg in messages],
            "temperature": config.temperature,
            "max_tokens": config.max_tokens,
            "top_p": config.top_p,
            "stream": True,
        }

        if config.stop_sequences:
            payload["stop"] = config.stop_sequences

        async with aiohttp.ClientSession() as session:
            async with session.post(
                url,
                json=payload,
                timeout=aiohttp.ClientTimeout(total=self.timeout)
            ) as response:
                if response.status != 200:
                    raise Exception(f"LMStudio error: {await response.text()}")

                # LMStudio streams in SSE format (OpenAI-compatible)
                async for line in response.content:
                    line = line.decode('utf-8').strip()
                    if line.startswith('data: '):
                        data_str = line[6:]  # Remove 'data: ' prefix
                        if data_str == '[DONE]':
                            break
                        try:
                            data = json.loads(data_str)
                            if "choices" in data and len(data["choices"]) > 0:
                                delta = data["choices"][0].get("delta", {})
                                content = delta.get("content", "")
                                if content:
                                    yield content
                        except json.JSONDecodeError:
                            continue

    async def list_models(self) -> List[str]:
        """
        List available models in LMStudio.

        LMStudio exposes loaded models via /v1/models endpoint.
        """
        url = f"{self.base_url}/v1/models"

        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                if response.status != 200:
                    raise Exception(f"Failed to list models: {await response.text()}")

                data = await response.json()
                # OpenAI-style response: {"data": [{"id": "model-name"}, ...]}
                return [model["id"] for model in data.get("data", [])]

    async def health_check(self) -> bool:
        """Check if LMStudio server is available"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.base_url}/v1/models",
                    timeout=aiohttp.ClientTimeout(total=5)
                ) as response:
                    return response.status == 200
        except Exception:
            return False

    async def get_loaded_model(self) -> Optional[str]:
        """
        Get currently loaded model in LMStudio.

        Returns the first model if multiple are loaded.
        """
        try:
            models = await self.list_models()
            return models[0] if models else None
        except Exception:
            return None
