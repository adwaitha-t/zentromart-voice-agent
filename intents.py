"""Intent detection helpers shared by the voice agent and the web chatbot.

Moved out of voice_agent_new.py unchanged so both can import them without
needing the microphone / Gnani libraries.
"""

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
