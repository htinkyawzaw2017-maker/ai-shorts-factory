# YouTube Shorts Automation (Local)

Full local pipeline to create a **horror short video**:
1. Generate script with OpenAI
2. Split by scenes (JSON structure)
3. Generate narration with ElevenLabs (with timestamps)
4. Generate scene images from placeholder image API
5. Build 1080x1920 vertical video with MoviePy + FFmpeg
6. Render word-by-word subtitles synced to narration
7. Export to `output/video.mp4`

## Project Structure

- `main.py` → controller
- `brain.py` → script generator
- `voice.py` → narration generator
- `image.py` → image downloader/generator
- `editor.py` → video editor
- `subtitle.py` → subtitle generator

## Step-by-step Run Instructions

1. **Install FFmpeg** (must be available on your PATH)
   - macOS: `brew install ffmpeg`
   - Ubuntu: `sudo apt-get install ffmpeg`

2. **Create and activate a virtual environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```
   Then edit `.env` and add your keys:
   - `OPENAI_API_KEY`
   - `ELEVENLABS_API_KEY`
   - optional image endpoint settings

5. **Run the pipeline**
   ```bash
   python main.py --topic "A cursed lullaby heard only at midnight" --scenes 6
   ```

6. **Get output video**
   - Final file: `output/video.mp4`
   - Intermediate files:
     - `output/script.json`
     - `output/audio/*.mp3`
     - `output/images/*.png`

## Notes
- If the placeholder image API fails, the app creates fallback local images so the pipeline still completes.
- Subtitle timing is generated from ElevenLabs alignment and displayed **word-by-word**.
