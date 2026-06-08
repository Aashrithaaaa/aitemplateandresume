import whisper
import os
import subprocess
import uuid

# Load model once (important)
model = whisper.load_model("base")


def convert_to_wav(input_path):
    try:
        output_path = f"{input_path}_{uuid.uuid4().hex}.wav"

        subprocess.run(
            ["ffmpeg", "-i", input_path, output_path],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )

        return output_path
    except Exception as e:
        return None


def extract_audio_text(file_path):
    try:
        # Convert to wav (handles .mpeg, .mp3, etc.)
        wav_path = convert_to_wav(file_path)

        if wav_path is None or not os.path.exists(wav_path):
            raise Exception("Audio conversion failed")

        # Transcribe
        result = model.transcribe(wav_path)

        # Clean up temp file
        try:
            os.remove(wav_path)
        except:
            pass

        return [{
            "text": result.get("text", "").strip(),
            "page": "audio",
            "source": os.path.basename(file_path)
        }]

    except Exception as e:
        return [{
            "text": f"Error processing audio: {str(e)}",
            "page": "audio",
            "source": os.path.basename(file_path)
        }]