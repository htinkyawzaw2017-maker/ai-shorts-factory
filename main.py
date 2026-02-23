"""main.py
End-to-end controller for local YouTube Shorts automation.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from dotenv import load_dotenv

from brain import ScriptBrain
from editor import VideoEditor
from image import ImageGenerator
from voice import VoiceGenerator


def run_pipeline(topic: str, scene_count: int = 6) -> str:
    """Run full pipeline and return final video path."""
    load_dotenv()

    output_dir = Path("output")
    audio_dir = output_dir / "audio"
    image_dir = output_dir / "images"

    output_dir.mkdir(parents=True, exist_ok=True)

    # 1) Generate JSON script.
    brain = ScriptBrain()
    script = brain.generate_script(topic=topic, scene_count=scene_count)

    script_path = output_dir / "script.json"
    script_path.write_text(json.dumps(script, indent=2), encoding="utf-8")

    scenes = script["scenes"]

    # 2) Generate narration audio + timestamps per scene.
    voice_gen = VoiceGenerator()
    audio_metadata = voice_gen.generate_all_scenes(scenes=scenes, audio_dir=audio_dir)

    # 3) Generate/download scene images.
    image_gen = ImageGenerator()
    image_paths = image_gen.generate_scene_images(scenes=scenes, image_dir=image_dir)

    # 4) Edit and export final vertical short.
    final_path = output_dir / "video.mp4"
    editor = VideoEditor(size=(1080, 1920), fps=30)
    editor.build_video(image_paths=image_paths, audio_metadata=audio_metadata, output_path=str(final_path))

    return str(final_path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Local YouTube Shorts automation")
    parser.add_argument("--topic", type=str, default="A cursed mirror in an abandoned hotel")
    parser.add_argument("--scenes", type=int, default=6)
    args = parser.parse_args()

    video_path = run_pipeline(topic=args.topic, scene_count=args.scenes)
    print(f"✅ Video exported to: {video_path}")
