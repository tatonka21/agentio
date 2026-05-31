"""
Image Generator - Free image generation via HuggingFace Inference API.
No API key required for basic usage (rate-limited).
"""
import aiohttp
import asyncio
import base64
from pathlib import Path
from typing import Optional, Dict, Any, List

# Free HuggingFace image models that don't require authentication
FREE_MODELS = {
    "sd": "stabilityai/stable-diffusion-2-1",
    "sd-tiny": "Ojimi/anime-kawai-diffusion",
    "minisd": "botp/stable-diffusion-v1-5",
    "flux": "black-forest-labs/FLUX.1-schnell"
}

class ImageGenerator:
    """Generate images using free HuggingFace Inference API."""

    def __init__(self, api_token: Optional[str] = None):
        self.api_token = api_token
        self.default_model = FREE_MODELS["sd-tiny"]  # Smallest model, fastest

    async def generate(
        self,
        prompt: str,
        model_name: str = "sd-tiny",
        negative_prompt: str = "",
        width: int = 512,
        height: int = 512,
        save_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """Generate an image from a text prompt."""
        model = FREE_MODELS.get(model_name, self.default_model)

        headers = {}
        if self.api_token:
            headers["Authorization"] = f"Bearer {self.api_token}"

        payload = {
            "inputs": prompt,
            "parameters": {
                "negative_prompt": negative_prompt,
                "width": width,
                "height": height
            }
        }

        url = f"https://api-inference.huggingface.co/models/{model}"

        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(url, headers=headers, json=payload, timeout=60) as resp:
                    if resp.status == 200:
                        image_bytes = await resp.read()

                        # Save if path provided
                        final_path = None
                        if save_path:
                            p = Path(save_path)
                            p.parent.mkdir(parents=True, exist_ok=True)
                            p.write_bytes(image_bytes)
                            final_path = str(p)

                        return {
                            "success": True,
                            "data": base64.b64encode(image_bytes).decode("utf-8"),
                            "format": "png",
                            "size": len(image_bytes),
                            "saved_path": final_path,
                            "model": model
                        }
                    elif resp.status == 503:
                        return {
                            "success": False,
                            "error": "Model is loading, please try again in a few seconds",
                            "model": model
                        }
                    else:
                        error_text = await resp.text()
                        return {
                            "success": False,
                            "error": f"HTTP {resp.status}: {error_text[:200]}",
                            "model": model
                        }
            except asyncio.TimeoutError:
                return {
                    "success": False,
                    "error": "Request timed out. The free tier may be slow.",
                    "model": model
                }
            except Exception as e:
                return {
                    "success": False,
                    "error": f"Error: {str(e)}",
                    "model": model
                }

    async def generate_variations(
        self,
        prompt: str,
        count: int = 4,
        model_name: str = "sd-tiny"
    ) -> List[Dict[str, Any]]:
        """Generate multiple image variations."""
        prompts = [
            f"{prompt}, variation {i+1}, different composition" 
            for i in range(count)
        ]
        tasks = [self.generate(p, model_name) for p in prompts]
        return await asyncio.gather(*tasks)

    @staticmethod
    def get_available_models() -> Dict[str, str]:
        """Get list of available free models."""
        return dict(FREE_MODELS)

    async def check_model_availability(self, model_name: str = "sd-tiny") -> bool:
        """Check if a model is currently available."""
        model = FREE_MODELS.get(model_name, self.default_model)
        url = f"https://api-inference.huggingface.co/models/{model}"

        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(url, timeout=10) as resp:
                    return resp.status == 200
            except Exception:
                return False