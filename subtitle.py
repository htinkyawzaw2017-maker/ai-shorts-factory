"""subtitle.py
Build word-by-word subtitle clips from timing metadata.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from moviepy import ImageClip
from PIL import Image, ImageDraw, ImageFont


class SubtitleGenerator:
    """Creates MoviePy overlay clips, one per word."""

    def __init__(self, size: Tuple[int, int] = (1080, 1920)) -> None:
        self.width, self.height = size

    def _render_word_image(self, word: str) -> np.ndarray:
        """Render a single word to an RGBA numpy image.

        This avoids ImageMagick dependency and keeps setup simpler locally.
        """
        canvas = Image.new("RGBA", (self.width, 220), (0, 0, 0, 0))
        draw = ImageDraw.Draw(canvas)

        try:
            font = ImageFont.truetype("DejaVuSans-Bold.ttf", 78)
        except OSError:
            font = ImageFont.load_default()

        bbox = draw.textbbox((0, 0), word, font=font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]

        x = (self.width - text_w) // 2
        y = (220 - text_h) // 2

        # Shadow + text for readability.
        draw.text((x + 3, y + 3), word, font=font, fill=(0, 0, 0, 170))
        draw.text((x, y), word, font=font, fill=(255, 255, 255, 255))

        return np.array(canvas)

    def create_word_clips(self, word_timings: List[Dict]) -> List[ImageClip]:
        """Create one clip per word with precise start/end timing."""
        clips: List[ImageClip] = []

        for word_meta in word_timings:
            word = word_meta["word"]
            start = float(word_meta["start"])
            end = float(word_meta["end"])
            duration = max(0.05, end - start)

            frame = self._render_word_image(word)
            clip = (
                ImageClip(frame)
                .with_start(start)
                .with_duration(duration)
                .with_position(("center", int(self.height * 0.78)))
            )
            clips.append(clip)

        return clips
