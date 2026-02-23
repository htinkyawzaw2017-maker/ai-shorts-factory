"""voice.py
Generate narration audio + timestamps with ElevenLabs API.
"""

from __future__ import annotations

import base64
import os
from pathlib import Path
from typing import Any, Dict, List

import requests


class VoiceGenerator:
    """Converts each scene narration into speech with word timings."""

    def __init__(self) -> None:
        self.api_key = os.getenv("ELEVENLABS_API_KEY", "")
        self.voice_id = os.getenv("ELEVENLABS_VOICE_ID", "EXAVITQu4vr4xnSDxMaL")
        self.model_id = os.getenv("ELEVENLABS_MODEL_ID", "eleven_multilingual_v2")
        self.base_url = os.getenv("ELEVENLABS_BASE_URL", "https://api.elevenlabs.io")

    def _alignment_to_words(self, alignment: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Convert character-level alignment from ElevenLabs into word timings."""
        chars = alignment.get("characters", [])
        starts = alignment.get("character_start_times_seconds", [])
        ends = alignment.get("character_end_times_seconds", [])

        words: List[Dict[str, Any]] = []
        current = []
        current_start = None
        current_end = None

        for ch, st, en in zip(chars, starts, ends):
            if ch.isspace():
                if current:
                    words.append(
                        {
                            "word": "".join(current),
                            "start": float(current_start),
                            "end": float(current_end),
                        }
                    )
                    current = []
                    current_start = None
                    current_end = None
                continue

            if current_start is None:
                current_start = st
            current.append(ch)
            current_end = en

        if current:
            words.append(
                {
                    "word": "".join(current),
                    "start": float(current_start),
                    "end": float(current_end),
                }
            )

        return words

    def generate_scene_audio(self, text: str, output_path: Path) -> Dict[str, Any]:
        """Generate one scene's narration file and return timing metadata."""
        if not self.api_key:
            raise ValueError("Missing ELEVENLABS_API_KEY in .env")

        url = f"{self.base_url}/v1/text-to-speech/{self.voice_id}/with-timestamps"
        payload = {
            "text": text,
            "model_id": self.model_id,
            "voice_settings": {"stability": 0.45, "similarity_boost": 0.85},
        }
        headers = {
            "xi-api-key": self.api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

        response = requests.post(url, headers=headers, json=payload, timeout=120)
        response.raise_for_status()

        data = response.json()
        audio_bytes = base64.b64decode(data["audio_base64"])
        output_path.write_bytes(audio_bytes)

        alignment = data.get("alignment") or data.get("normalized_alignment") or {}
        words = self._alignment_to_words(alignment)
        duration = max((w["end"] for w in words), default=0.0)

        return {
            "audio_path": str(output_path),
            "duration": duration,
            "words": words,
        }

    def generate_all_scenes(self, scenes: List[Dict[str, Any]], audio_dir: Path) -> List[Dict[str, Any]]:
        """Generate audio for every scene in order."""
        audio_dir.mkdir(parents=True, exist_ok=True)
        results = []

        for scene in scenes:
            sid = scene["scene_id"]
            text = scene["narration"]
            scene_audio_path = audio_dir / f"scene_{sid}.mp3"
            metadata = self.generate_scene_audio(text, scene_audio_path)
            results.append(metadata)

        return results
