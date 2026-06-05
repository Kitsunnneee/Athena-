"""
Abstract LLM interface supporting multiple providers (Ollama, LMStudio, etc.)
"""

from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any, AsyncIterator
from enum import Enum
from pydantic import BaseModel, Field


class LLMProvider(str, Enum):
    """Supported LLM providers"""
    OLLAMA = "ollama"
    LMSTUDIO = "lmstudio"


class ModelConfig(BaseModel):
    """Configuration for an LLM model"""
    provider: LLMProvider
    model_name: str
    temperature: float = 0.7
    max_tokens: Optional[int] = None
    top_p: float = 0.9
    top_k: int = 40
    repeat_penalty: float = 1.1
    context_window: int = 4096
    stop_sequences: List[str] = Field(default_factory=list)

    class Config:
        use_enum_values = True


class Message(BaseModel):
    """Chat message"""
    role: str  # "system", "user", "assistant"
    content: str


class LLMResponse(BaseModel):
    """Response from LLM"""
    content: str
    model: str
    provider: str
    tokens_used: Optional[int] = None
    finish_reason: Optional[str] = None


class BaseLLMProvider(ABC):
    """Abstract base class for LLM providers"""

    def __init__(self, base_url: str, timeout: int = 120):
        self.base_url = base_url
        self.timeout = timeout

    @abstractmethod
    async def generate(
        self,
        messages: List[Message],
        config: ModelConfig,
        stream: bool = False
    ) -> LLMResponse:
        """Generate completion from messages"""
        pass

    @abstractmethod
    async def stream_generate(
        self,
        messages: List[Message],
        config: ModelConfig
    ) -> AsyncIterator[str]:
        """Stream completion from messages"""
        pass

    @abstractmethod
    async def list_models(self) -> List[str]:
        """List available models"""
        pass

    @abstractmethod
    async def health_check(self) -> bool:
        """Check if provider is available"""
        pass


class LLMRouter:
    """
    Routes requests to appropriate LLM provider.
    Supports multiple providers and intelligent model selection.
    """

    def __init__(self, config_path: Optional[str] = None):
        self.providers: Dict[LLMProvider, BaseLLMProvider] = {}
        self.model_configs: Dict[str, ModelConfig] = {}
        self.default_provider = LLMProvider.OLLAMA

        if config_path:
            self._load_config(config_path)

    def register_provider(self, provider_type: LLMProvider, provider: BaseLLMProvider):
        """Register a new LLM provider"""
        self.providers[provider_type] = provider

    def register_model(self, name: str, config: ModelConfig):
        """Register a model configuration"""
        self.model_configs[name] = config

    async def generate(
        self,
        messages: List[Message],
        model_name: Optional[str] = None,
        config: Optional[ModelConfig] = None,
        stream: bool = False
    ) -> LLMResponse:
        """
        Generate completion using specified model or default.

        Args:
            messages: List of conversation messages
            model_name: Name of model to use (from registered configs)
            config: Direct model config (overrides model_name)
            stream: Whether to stream response

        Returns:
            LLMResponse with generated content
        """
        # Determine config
        if config is None:
            if model_name and model_name in self.model_configs:
                config = self.model_configs[model_name]
            else:
                raise ValueError(f"Model '{model_name}' not found. Register it first.")

        # Get provider
        provider = self.providers.get(config.provider)
        if not provider:
            raise ValueError(f"Provider '{config.provider}' not registered")

        # Generate
        if stream:
            return provider.stream_generate(messages, config)
        else:
            return await provider.generate(messages, config, stream=False)

    async def stream_generate(
        self,
        messages: List[Message],
        model_name: str
    ) -> AsyncIterator[str]:
        """Stream generation"""
        config = self.model_configs.get(model_name)
        if not config:
            raise ValueError(f"Model '{model_name}' not found")

        provider = self.providers.get(config.provider)
        if not provider:
            raise ValueError(f"Provider '{config.provider}' not registered")

        async for chunk in provider.stream_generate(messages, config):
            yield chunk

    async def list_available_models(self) -> Dict[str, List[str]]:
        """List all available models from all providers"""
        models = {}
        for provider_type, provider in self.providers.items():
            try:
                models[provider_type.value] = await provider.list_models()
            except Exception as e:
                models[provider_type.value] = [f"Error: {str(e)}"]
        return models

    async def health_check_all(self) -> Dict[str, bool]:
        """Check health of all providers"""
        health = {}
        for provider_type, provider in self.providers.items():
            health[provider_type.value] = await provider.health_check()
        return health

    def _load_config(self, config_path: str):
        """Load model configurations from file"""
        # TODO: Implement config file loading (YAML/JSON)
        pass

    def get_recommended_model(self, task_type: str) -> str:
        """
        Get recommended model for a task type.

        Task types:
        - "search": Fast, cheap model for search query generation
        - "reasoning": Powerful model for complex reasoning
        - "code": Code-specialized model
        - "validation": Factually accurate model
        - "embedding": Embedding model
        """
        recommendations = {
            "search": "llama-3.2-3b",
            "reasoning": "deepseek-r1-70b",
            "code": "deepseek-coder-33b",
            "validation": "qwen-2.5-32b",
            "critique": "llama-3.3-70b",
            "embedding": "nomic-embed-text",
        }
        return recommendations.get(task_type, "llama-3.2-3b")
