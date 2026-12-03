
import csv
import uuid
from datetime import datetime
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
TICKETS_FILE = DATA_DIR / "created_tickets.csv"


def create_ticket():
    print("\n=== ZentroMart Support Ticket ===")

    customer_id = input("Enter customer ID: ").strip()
    order_id = input("Enter order ID (or press Enter if not applicable): ").strip()
    issue = input("Describe the customer's issue: ").strip()
    priority = input("Priority (low/medium/high): ").strip().lower()

    if not customer_id or not issue:
        print("Ticket not created: customer ID and issue are required.")
        return

    if priority not in {"low", "medium", "high"}:
        priority = "medium"

    ticket = {
        "ticket_id": "ZT-" + uuid.uuid4().hex[:8].upper(),
        "customer_id": customer_id,
        "order_id": order_id,
        "issue": issue,
        "priority": priority,
        "status": "open",
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }

    fields = list(ticket.keys())

    try:
        file_exists = TICKETS_FILE.exists()
        with TICKETS_FILE.open("a", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fields)

            if not file_exists or TICKETS_FILE.stat().st_size == 0:
                writer.writeheader()

            writer.writerow(ticket)

        print("\nTicket created successfully.")
        print(f"Ticket ID: {ticket['ticket_id']}")
        print(f"Status: {ticket['status']}")

    except OSError as error:
        print(f"Ticket creation failed: {error}")


if __name__ == "__main__":
    create_ticket()


def create_ticket_voice(get_voice_input, speak):
    """Create a support ticket using voice input and spoken prompts."""

    speak("Please say your customer ID.")
    customer_id = get_voice_input().strip()

    if not customer_id:
        speak("Customer ID is required. The ticket was not created.")
        return

    speak("Please say your order ID, or say skip if not applicable.")
    order_id = get_voice_input().strip()

    if order_id.lower() in {"skip", "no", "not applicable", "none"}:
        order_id = ""

    speak("Please describe your issue.")
    issue = get_voice_input().strip()

    if not issue:
        speak("The issue description is required. The ticket was not created.")
        return

    speak("Please say the priority: low, medium, or high.")
    priority_input = get_voice_input().strip().lower()

    if "high" in priority_input:
        priority = "high"
    elif "low" in priority_input:
        priority = "low"
    else:
        priority = "medium"

    ticket = {
        "ticket_id": "ZT-" + uuid.uuid4().hex[:8].upper(),
        "customer_id": customer_id,
        "order_id": order_id,
        "issue": issue,
        "priority": priority,
        "status": "open",
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }

    fields = list(ticket.keys())

    try:
        TICKETS_FILE.parent.mkdir(parents=True, exist_ok=True)
        file_exists = TICKETS_FILE.exists()

        with TICKETS_FILE.open(
            "a", newline="", encoding="utf-8"
        ) as file:
            writer = csv.DictWriter(file, fieldnames=fields)

            if not file_exists or TICKETS_FILE.stat().st_size == 0:
                writer.writeheader()

            writer.writerow(ticket)

        confirmation = (
            f"Your support ticket was created successfully. "
            f"Your ticket ID is {ticket['ticket_id']}. "
            f"Your ticket status is open. "
            f"The priority is {priority}."
        )

        print("\n" + confirmation)
        speak(confirmation)
        return ticket

    except OSError as error:
        print(f"Ticket creation failed: {error}")
        speak("Sorry, I could not save your support ticket. Please try again.")
        return None

