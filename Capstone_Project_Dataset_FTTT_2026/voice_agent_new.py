
import os
import sounddevice as sd
import soundfile as sf
from scipy.io.wavfile import write
from dotenv import load_dotenv

from gnani.stt import GnaniSTTClient
from gnani.tts import GnaniTTSClient

from agent import answer_question
from order_lookup import lookup_order_voice
from create_ticket import create_ticket_voice


# --------------------------------------------------
# 1. LOAD CONFIGURATION
# --------------------------------------------------

load_dotenv()

api_key = os.getenv("GNANI_API_KEY")

if not api_key:
    raise SystemExit(
        "ERROR: GNANI_API_KEY not found in your .env file."
    )

stt_client = GnaniSTTClient(api_key=api_key)
tts_client = GnaniTTSClient(api_key=api_key)


# --------------------------------------------------
# 2. RECORD CUSTOMER VOICE
# --------------------------------------------------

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


# --------------------------------------------------
# 3. CONVERT SPEECH TO TEXT
# --------------------------------------------------

def transcribe_audio(filename):
    print("\nConverting speech to text...")

    result = stt_client.transcribe(
        filename,
        language_code="en-IN"
    )

    transcript = result.get("transcript", "").strip()

    print("\nYou said:", transcript)

    return transcript


# --------------------------------------------------
# 4. GET VOICE INPUT DURING A WORKFLOW
# --------------------------------------------------

def get_voice_input():
    record_audio("voice_input.wav", duration=5)

    return transcribe_audio("voice_input.wav")


# --------------------------------------------------
# 5. CONVERT RESPONSE TO SPEECH
# --------------------------------------------------

def speak_response(text):
    if not text:
        return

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

    response_audio, sample_rate = sf.read(filename)

    print("Playing response...")

    sd.play(response_audio, sample_rate)
    sd.wait()


# --------------------------------------------------
# 6. DETECT ORDER-TRACKING REQUESTS
# --------------------------------------------------

def is_order_request(message):
    message = message.lower().strip()

    order_phrases = [
        "where is my order",
        "where's my order",
        "where is the order",
        "track my order",
        "track the order",
        "order status",
        "check my order",
        "check order",
        "track order",
        "delivery status",
        "my delivery",
        "order tracking",
        "check delivery",
        "when will my order arrive",
        "when will my order be delivered",
        "has my order shipped",
        "has my order been delivered",
        "order update",
        "order"
    ]

    return any(phrase in message for phrase in order_phrases)


# --------------------------------------------------
# 7. DETECT COMPLAINTS AND TICKET REQUESTS
# --------------------------------------------------

def is_ticket_request(message):
    message = message.lower().strip()

    # Explicit requests to contact support or create tickets
    ticket_phrases = [
        "ticket",
        "complaint",
        "complain",
        "complaining",
        "customer support",
        "human support",
        "human agent",
        "talk to a human",
        "talk to an agent",
        "speak to a person",
        "contact support",
        "contact customer service",
        "report a problem",
        "report an issue",
        "raise an issue",
        "raise a concern",
        "not satisfied",
        "bad experience",
        "file a complaint",
        "create a ticket",
        "open a ticket",
        "raise a ticket",
        "need help from support",
        "speak to support",
        "connect me to support",
        "customer service",
        "escalate this issue",
        "escalate my issue",
        "i want to complain",
        "i have a complaint",
        "i want to raise a complaint",
        "i want to raise an issue",
        "i want to report",
        "i need a human",
        "i want to talk to someone",
        "i want to speak to someone"
    ]

    if any(phrase in message for phrase in ticket_phrases):
        return True

    # Detect common negative customer experiences.
    # These checks help catch complaints that do not explicitly
    # mention the word "ticket" or "complaint".
    complaint_phrases = [
        "i am unhappy",
        "i'm unhappy",
        "i am angry",
        "i'm angry",
        "i am frustrated",
        "i'm frustrated",
        "very disappointed",
        "this is disappointing",
        "this is unacceptable",
        "terrible service",
        "poor service",
        "worst service",
        "my product is damaged",
        "item is damaged",
        "product is defective",
        "wrong item",
        "received the wrong",
        "missing item",
        "item is missing",
        "package is damaged",
        "i received a damaged",
        "i was charged twice",
        "charged twice",
        "money was deducted",
        "refund not received",
        "refund has not arrived",
        "not received my refund",
        "delivery person was rude",
        "your service is bad",
        "i want to report a problem"
    ]

    return any(phrase in message for phrase in complaint_phrases)


# --------------------------------------------------
# 8. DETECT POLICY QUESTIONS
# --------------------------------------------------

def is_policy_question(message):
    message = message.lower().strip()

    policy_phrases = [
        "refund policy",
        "return policy",
        "exchange policy",
        "cancellation policy",
        "how can i return",
        "how do i return",
        "how to return",
        "how can i get a refund",
        "how do i get a refund",
        "how to get a refund",
        "can i cancel",
        "how do i cancel",
        "how to cancel",
        "return an item",
        "return my product",
        "exchange an item",
        "delivery policy",
        "shipping policy",
        "payment methods",
        "cash on delivery",
        "warranty policy"
    ]

    return any(phrase in message for phrase in policy_phrases)


# --------------------------------------------------
# 9. MAIN VOICE AGENT
# --------------------------------------------------

def main():
    print("=" * 50)
    print("       ZENTROMART VOICE SUPPORT AGENT")
    print("=" * 50)

    print("\nYou can ask about:")
    print("- Refunds, returns, and cancellations")
    print("- Order status and delivery")
    print("- Complaints and support tickets")
    print("- Other customer service questions")

    print("\nPress Ctrl+C to exit.")
    print("-" * 50)

    while True:
        try:
            # Listen to the customer's initial request
            record_audio("voice_input.wav", duration=5)

            transcript = transcribe_audio("voice_input.wav")

            if not transcript:
                speak_response(
                    "Sorry, I couldn't understand you. "
                    "Please speak clearly and try again."
                )
                continue

            message = transcript.lower().strip()

            # Debugging information to help identify routing issues
            print("\n--- Request Routing ---")
            print("Transcript:", repr(transcript))
            print("Order request:", is_order_request(message))
            print("Ticket request:", is_ticket_request(message))
            print("Policy question:", is_policy_question(message))
            print("-----------------------")

            # IMPORTANT: Check complaints before policy questions.
            # This prevents a complaint mentioning a refund or return
            # from being handled only as a policy question.

            if is_ticket_request(message):
                speak_response(
                    "I'm sorry you're experiencing this issue. "
                    "I can help create a support ticket."
                )

                create_ticket_voice(
                    get_voice_input,
                    speak_response
                )

            elif is_order_request(message):
                speak_response(
                    "I can help you check your order. "
                    "Let's verify your details first."
                )

                lookup_order_voice(
                    get_voice_input,
                    speak_response
                )

            else:
                # Retrieve an answer from the local knowledge base
                answer = answer_question(transcript)

                if answer:
                    speak_response(answer)
                else:
                    speak_response(
                        "Sorry, I couldn't find a reliable answer "
                        "to your question. You can ask me about "
                        "refunds, returns, cancellations, or delivery, "
                        "or ask to create a support ticket."
                    )

        except KeyboardInterrupt:
            print("\n\nVoice agent stopped.")
            break

        except Exception as error:
            print(
                "\nSomething went wrong:",
                type(error).__name__,
                str(error)
            )

            speak_response(
                "Sorry, something went wrong. "
                "Please try again."
            )


# --------------------------------------------------
# 10. START THE APPLICATION
# --------------------------------------------------

if __name__ == "__main__":
    main()
