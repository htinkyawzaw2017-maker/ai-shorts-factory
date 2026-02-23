"""image.py
Download/generate scene images from a placeholder image endpoint.
"""

from __future__ import annotations

import base64
import os
from io import BytesIO
from pathlib import Path
from typing import Dict, List

import requests
from PIL import Image, ImageDraw, ImageFont


class ImageGenerator:
    """Gets an image per scene (or creates a local fallback placeholder)."""

    def __init__(self) -> None:
        self.api_url = os.getenv("IMAGE_API_URL", "https://example.com/generate-image")
        self.api_key = os.getenv("IMAGE_API_KEY", "")

    def _save_fallback_image(self, prompt: str, output_path: Path) -> None:
        """Create a simple fallback image with prompt text."""
        img = Image.new("RGB", (1080, 1920), color=(15, 15, 20))
        draw = ImageDraw.Draw(img)

        try:
            font = ImageFont.truetype("DejaVuSans-Bold.ttf", 44)
        except OSError:
            font = ImageFont.load_default()

        text = f"Fallback Image\n\n{prompt[:180]}"
        draw.multiline_text((80, 300), text, fill=(235, 235, 235), font=font, spacing=14)
        img.save(output_path)

    def _download_image(self, prompt: str, output_path: Path) -> None:
        """Call placeholder HTTP image endpoint and save the output."""
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        payload = {"prompt": prompt, "width": 1080, "height": 1920}

        try:
            response = requests.post(self.api_url, json=payload, headers=headers, timeout=120)
            response.raise_for_status()

            # Support multiple response formats for flexibility.
            content_type = response.headers.get("content-type", "")
            if "image/" in content_type:
                output_path.write_bytes(response.content)
                return

            data = response.json()
            if "image_url" in data:
                img_resp = requests.get(data["image_url"], timeout=120)
                img_resp.raise_for_status()
                output_path.write_bytes(img_resp.content)
                return

            if "image_base64" in data:
                output_path.write_bytes(base64.b64decode(data["image_base64"]))
                return

            raise ValueError("Unknown image API response format")

        except Exception:
            # Beginners-friendly fallback so pipeline still runs end-to-end locally.
            self._save_fallback_image(prompt, output_path)

    def generate_scene_images(self, scenes: List[Dict], image_dir: Path) -> List[str]:
        """Generate one image per scene and return file paths."""
        image_dir.mkdir(parents=True, exist_ok=True)
        image_paths: List[str] = []

        for scene in scenes:
            sid = scene["scene_id"]
            output_path = image_dir / f"scene_{sid}.png"
            self._download_image(scene["image_prompt"], output_path)
            image_paths.append(str(output_path))

        return image_paths
