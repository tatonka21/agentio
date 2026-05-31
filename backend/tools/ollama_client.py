"""
Ollama Client - Handles communication with local Ollama LLM.
Supports multiple models for different agent types.
"""
import json
import aiohttp
import asyncio
from typing import Optional, Dict, Any, AsyncGenerator

# Default Ollama endpoint
DEFAULT_OLLAMA_URL = "http://127.0.0.1:11434"

class OllamaClient:
    """Client for interacting with Ollama API."""

    # Model recommendations per agent type
    AGENT_MODELS = {
        "book_writer": "llama3",
        "ecourse_builder": "llama3",
        "magazine_writer": "llama3",
        "agent_architect": "mixtral",
        "agent_builder": "codellama",
        "coding_agent": "codellama"
    }

    def __init__(self, base_url: str = None):
        self.base_url = base_url or DEFAULT_OLLAMA_URL

    async def generate(
        self,
        prompt: str,
        model: str = "llama3",
        system_prompt: str = None,
        max_tokens: int = 2048,
        temperature: float = 0.7
    ) -> Dict[str, Any]:
        """Send a generation request to Ollama and get response."""
        url = f"{self.base_url}/api/generate"

        payload = {
            "model": model,
            "prompt": prompt,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "stream": False
        }
        if system_prompt:
            payload["system"] = system_prompt

        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(url, json=payload, timeout=120) as resp:
                    resp.raise_for_status()
                    data = await resp.json()
                    return {
                        "text": data.get("response", ""),
                        "model": model,
                        "tokens": data.get("eval_count", 0),
                        "total_duration": data.get("total_duration", 0)
                    }
            except asyncio.TimeoutError:
                return {"error": "Request timed out", "text": ""}
            except aiohttp.ClientError as e:
                return {"error": f"Ollama error: {str(e)}", "text": ""}

    async def stream_generate(
        self,
        prompt: str,
        model: str = "llama3",
        system_prompt: str = None
    ) -> AsyncGenerator[str, None]:
        """Stream generation from Ollama token by token."""
        url = f"{self.base_url}/api/generate"

        payload = {
            "model": model,
            "prompt": prompt,
            "stream": True
        }
        if system_prompt:
            payload["system"] = system_prompt

        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(url, json=payload, timeout=300) as resp:
                    resp.raise_for_status()
                    async for line in resp.content:
                        if line:
                            try:
                                data = json.loads(line)
                                token = data.get("response", "")
                                if token:
                                    yield token
                                if data.get("done", False):
                                    break
                            except json.JSONDecodeError:
                                continue
            except Exception as e:
                yield f"\n[Error: {str(e)}]"

    async def list_models(self) -> list:
        """List available models from Ollama."""
        url = f"{self.base_url}/api/tags"
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(url) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        return [m["name"] for m in data.get("models", [])]
                    return []
            except Exception:
                return []

    async def is_available(self) -> bool:
        """Check if Ollama server is running."""
        url = f"{self.base_url}"
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(url, timeout=5) as resp:
                    return resp.status == 200
            except Exception:
                return False

    @staticmethod
    def get_model_for_agent(agent_type: str) -> str:
        """Get the recommended model for a given agent type."""
        return OllamaClient.AGENT_MODELS.get(agent_type, "llama3")