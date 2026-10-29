
import os
from dotenv import load_dotenv
from gnani.stt import GnaniSTTClient

load_dotenv()

api_key = os.getenv("GNANI_API_KEY")

if not api_key:
    raise SystemExit("ERROR: GNANI_API_KEY not found in .env")

audio_file = "zentromart_test.wav"

if not os.path.exists(audio_file):
    raise SystemExit(
        f"ERROR: {audio_file} not found. "
        "Make sure it is in the project folder."
    )

try:
    client = GnaniSTTClient(api_key=api_key)

    print("Sending audio to Gnani STT...")

    result = client.transcribe(
        audio_file,
        language_code="en-IN"
    )

    print("\nSTT test successful!")
    print("Transcribed text:", result["transcript"])

except Exception as error:
    print("\nGnani STT test failed.")
    print(type(error).__name__, str(error))
