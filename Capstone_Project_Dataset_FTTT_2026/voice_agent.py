
import os
import sounddevice as sd
import soundfile as sf
from scipy.io.wavfile import write
from dotenv import load_dotenv
from gnani.stt import GnaniSTTClient
from gnani.tts import GnaniTTSClient
from agent import answer_question

load_dotenv()

api_key = os.getenv("GNANI_API_KEY")

if not api_key:
    raise SystemExit("ERROR: GNANI_API_KEY not found in .env")

stt_client = GnaniSTTClient(api_key=api_key)
tts_client = GnaniTTSClient(api_key=api_key)


def record_audio(filename="voice_input.wav", duration=5):
    sample_rate = 16000

    print(f"\nSpeak now! Recording for {duration} seconds...")

    audio = sd.rec(
        int(duration * sample_rate),
        samplerate=sample_rate,
        channels=1,
        dtype="int16"
    )

    sd.wait()
    write(filename, sample_rate, audio)

    print(f"Recording saved: {filename}")
    return filename


def transcribe_audio(filename):
    print("\nConverting speech to text...")

    result = stt_client.transcribe(
        filename,
        language_code="en-IN"
    )

    transcript = result["transcript"]
    print("You said:", transcript)

    return transcript


def speak_response(text):
    print("\nZentroMart Support:", text)

    audio = tts_client.synthesize(
        text,
        voice="Kaveri",
        model="timbre-v2.5",
        language="en-IN",
        speed=1.0
    )

    filename = "zentromart_response.wav"

    with open(filename, "wb") as file:
        file.write(audio)

    print("\nPlaying response...")

    response_audio, sample_rate = sf.read(filename)
    sd.play(response_audio, sample_rate)
    sd.wait()


def main():
    print("=" * 45)
    print("   ZentroMart Voice Support Agent")
    print("=" * 45)
    print("Ask about refunds, returns, cancellations,")
    print("or delivery policies.")
    print("Press Ctrl+C to exit.")
    print("-" * 45)

    while True:
        try:
            record_audio()

            transcript = transcribe_audio("voice_input.wav")

            if not transcript or not transcript.strip():
                print("Sorry, I couldn't understand. Please try again.")
                continue

            answer = answer_question(transcript)

            if answer:
                speak_response(answer)

        except KeyboardInterrupt:
            print("\nVoice agent stopped.")
            break

        except Exception as error:
            print("\nSomething went wrong.")
            print(type(error).__name__, str(error))


if __name__ == "__main__":
    main()
