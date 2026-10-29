import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
ENV_PATH = BASE_DIR / ".env"

load_dotenv(ENV_PATH)

print("Looking for .env at:", ENV_PATH)
print("Does .env exist?", ENV_PATH.is_file())
print("API key loaded?", bool(os.getenv("OPENAI_API_KEY")))
import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

# Load the API key from the .env file in this folder
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise ValueError(
        "OPENAI_API_KEY not found. Check your .env file."
    )

client = OpenAI(api_key=api_key)


def ask_support_agent(question):
    response = client.responses.create(
        model="gpt-4.1-mini",
        instructions=(
            "You are ZentroMart's AI customer support assistant. "
            "Introduce yourself as an AI assistant. "
            "Be polite, clear, and concise. "
            "Do not invent order details or company policies. "
            "If you do not have enough information, say so."
        ),
        input=question,
    )

    return response.output_text


if __name__ == "__main__":
    print("ZentroMart AI Support Agent")
    print("Type 'exit' to stop.\n")

    while True:
        question = input("Customer: ").strip()

        if question.lower() == "exit":
            print("Goodbye!")
            break

        if not question:
            continue

        try:
            answer = ask_support_agent(question)
            print(f"\nAgent: {answer}\n")
        except Exception as error:
            print(f"\nAPI error: {error}\n")
