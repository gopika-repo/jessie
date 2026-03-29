import os
import httpx  # type: ignore
import zipfile
import io
from pathlib import Path

def download_file(url, dest_path):
    print(f"Downloading {url} to {dest_path}...")
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    with httpx.stream("GET", url, follow_redirects=True) as response:
        response.raise_for_status()
        with open(dest_path, "wb") as f:
            for chunk in response.iter_bytes(chunk_size=8192):
                f.write(chunk)
    print("Done.")

def setup_models():
    base_dir = Path(__file__).parent.parent
    models_dir = base_dir / "models"
    
    # ── 1. Piper Binary (Standalone Executable) ──────────────────────
    piper_dir = models_dir / "piper"
    piper_exe = piper_dir / "piper.exe"
    
    if not piper_exe.exists():
        print("Piper binary not found. Downloading standalone version for Windows...")
        # Latest stable release for windows
        piper_url = "https://github.com/rhasspy/piper/releases/download/2023.11.14-2/piper_windows_amd64.zip"
        try:
            with httpx.Client(follow_redirects=True) as client:
                r = client.get(piper_url)
                r.raise_for_status()
                with zipfile.ZipFile(io.BytesIO(r.content)) as z:
                    # Extract everything to models/piper
                    z.extractall(piper_dir)
            print("✅ Piper binary extracted successfully.")
        except Exception as e:
            print(f"❌ Failed to download Piper binary: {e}")

    # ── 2. Piper Voice Model (from Hugging Face) ─────────────────────
    voice_base_url = "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/"
    voice_model = "en_US-lessac-medium.onnx"
    voice_config = "en_US-lessac-medium.onnx.json"
    
    if not (piper_dir / voice_model).exists():
        download_file(f"{voice_base_url}{voice_model}?download=true", piper_dir / voice_model)
    if not (piper_dir / voice_config).exists():
        download_file(f"{voice_base_url}{voice_config}?download=true", piper_dir / voice_config)

    print("\nVoice models and binary setup complete!")
    print(f"Piper: {piper_exe}")
    print("Note: For Porcupine (wake word), you need to provide your 'hey-nova.ppn' and Access Key in backend/voice/config.yaml")

if __name__ == "__main__":
    setup_models()
