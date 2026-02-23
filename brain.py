"""brain.py
Generate a structured horror shorts script using OpenAI.
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict

from openai import OpenAI


class ScriptBrain:
    """Handles script generation with the OpenAI API."""

    def __init__(self) -> None:
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    def generate_script(self, topic: str, scene_count: int = 6) -> Dict[str, Any]:
        """Generate a JSON script split into scenes.

        Expected schema:
        {
          "title": "...",
          "hook": "...",
          "scenes": [
            {
              "scene_id": 1,
              "narration": "...",
              "image_prompt": "..."
            }
          ],
          "ending_cta": "..."
        }
        """

        system_prompt = (
            "You are a horror YouTube Shorts writer. "
            "Return valid JSON only. Keep it suspenseful, concise, and visual."
        )

        user_prompt = f"""
Create a horror YouTube Shorts script about: {topic}

Rules:
- Exactly {scene_count} scenes.
- Each scene narration should be 1-2 short sentences for fast pacing.
- Make scenes progressively scarier.
- Each scene needs a cinematic image prompt.
- No markdown, no explanation, JSON only.

JSON keys:
- title (string)
- hook (string)
- scenes (array of objects with: scene_id int, narration string, image_prompt string)
- ending_cta (string)
""".strip()

        response = self.client.chat.completions.create(
            model=self.model,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.9,
        )

        raw_json = response.choices[0].message.content
        script = json.loads(raw_json)

        # Small guardrail for beginners: ensure scene_id exists and is ordered.
        for i, scene in enumerate(script.get("scenes", []), start=1):
            scene.setdefault("scene_id", i)

        return script
