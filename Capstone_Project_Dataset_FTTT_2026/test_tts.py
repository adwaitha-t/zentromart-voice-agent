
import os
from dotenv import load_dotenv
from gnani.tts import GnaniTTSClient

load_dotenv()

api_key = os.getenv("GNANI_API_KEY")

if not api_key:
    raise SystemExit("GNANI_API_KEY is missing from .env")

try:
    client = GnaniTTSClient(api_key=api_key)

    text = (
        "Hello! Welcome to ZentroMart customer support. "
        "How can I help you today?"
    )

    audio = client.synthesize(
        text,
        voice="Kaveri",
        model="timbre-v2.5",
        language="en-IN",
        speed=1.0,
    )

    output_file = "zentromart_test.wav"

    with open(output_file, "wb") as file:
        file.write(audio)

    print("Text-to-speech succeeded!")
    print(f"Audio saved to: {output_file}")

except Exception as error:
    print("Gnani TTS test failed.")
    print(type(error).__name__, str(error))
