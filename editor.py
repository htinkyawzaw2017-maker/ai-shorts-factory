"""editor.py
Combine scene images, scene audio, and subtitles into final 9:16 video.
"""

from __future__ import annotations

from typing import Dict, List, Tuple

from moviepy import (
    AudioFileClip,
    CompositeVideoClip,
    ImageClip,
    concatenate_audioclips,
    concatenate_videoclips,
)

from subtitle import SubtitleGenerator


class VideoEditor:
    """Assembles all assets into /output/video.mp4."""

    def __init__(self, size: Tuple[int, int] = (1080, 1920), fps: int = 30) -> None:
        self.size = size
        self.fps = fps

    def _fit_vertical(self, image_path: str, duration: float) -> ImageClip:
        """Load image and crop/resize to 1080x1920 while preserving aspect ratio."""
        target_w, target_h = self.size
        clip = ImageClip(image_path).with_duration(duration)

        scale = max(target_w / clip.w, target_h / clip.h)
        resized = clip.resized(scale)
        cropped = resized.cropped(
            x_center=resized.w / 2,
            y_center=resized.h / 2,
            width=target_w,
            height=target_h,
        )
        return cropped

    def build_video(
        self,
        image_paths: List[str],
        audio_metadata: List[Dict],
        output_path: str,
    ) -> None:
        """Create final composite video with subtitles synced word-by-word."""

        base_video_clips = []
        scene_audio_clips = []

        # Build scene-level visuals and audio.
        for image_path, meta in zip(image_paths, audio_metadata):
            duration = max(meta["duration"], 0.1)
            base_video_clips.append(self._fit_vertical(image_path, duration))
            scene_audio_clips.append(AudioFileClip(meta["audio_path"]))

        visual_track = concatenate_videoclips(base_video_clips, method="compose")
        audio_track = concatenate_audioclips(scene_audio_clips)

        # Flatten all scene words to global timeline.
        global_words = []
        t_cursor = 0.0
        for meta in audio_metadata:
            for word_meta in meta["words"]:
                global_words.append(
                    {
                        "word": word_meta["word"],
                        "start": t_cursor + float(word_meta["start"]),
                        "end": t_cursor + float(word_meta["end"]),
                    }
                )
            t_cursor += meta["duration"]

        subtitle_generator = SubtitleGenerator(size=self.size)
        word_clips = subtitle_generator.create_word_clips(global_words)

        final = CompositeVideoClip([visual_track, *word_clips], size=self.size).with_audio(audio_track)

        final.write_videofile(
            output_path,
            fps=self.fps,
            codec="libx264",
            audio_codec="aac",
            ffmpeg_params=["-pix_fmt", "yuv420p"],
        )

        # Clean close for file handles.
        final.close()
        visual_track.close()
        audio_track.close()
        for c in scene_audio_clips:
            c.close()
