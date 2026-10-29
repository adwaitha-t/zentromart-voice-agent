
import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"

orders = pd.read_csv(DATA_DIR / "orders.csv", dtype=str).fillna("")
customers = pd.read_csv(DATA_DIR / "customers.csv", dtype=str).fillna("")
items = pd.read_csv(DATA_DIR / "order_items.csv", dtype=str).fillna("")


def lookup_order():
    print("\n=== ZentroMart Order Lookup ===")

    order_id = input("Enter order ID: ").strip()

    matches = orders[orders["order_id"] == order_id]

    if matches.empty:
        print("Order not found. Please check the order ID.")
        return

    order = matches.iloc[0]
    customer_matches = customers[
        customers["customer_id"] == order["customer_id"]
    ]

    if customer_matches.empty:
        print("Customer record not found. Please contact support.")
        return

    customer = customer_matches.iloc[0]

    print("\nCustomer verification required.")
    print("Choose ONE verification method:")
    print("1. Last 4 digits of registered phone number")
    print("2. Delivery pincode for this order")

    verified = False

    for attempt in range(2):
        method = input("Enter 1 or 2: ").strip()

        if method == "1":
            answer = input("Enter the last 4 phone digits: ").strip()
            registered_phone = str(customer["phone"]).strip()
            expected = registered_phone[-4:]
            verified = len(answer) == 4 and answer == expected

        elif method == "2":
            answer = input("Enter the delivery pincode: ").strip()
            expected = str(order["delivery_pincode"]).strip()
            verified = bool(expected) and answer == expected

        else:
            print("Invalid choice.")
            verified = False

        if verified:
            break

        print("Verification failed.")

        if attempt == 0:
            print("You have one more attempt.")

    if not verified:
        print(
            "Verification unsuccessful. "
            "Order details cannot be shared. "
            "Please contact support from your registered phone."
        )
        return

    print("\n=== Verified Order Details ===")
    print(f"Order ID: {order['order_id']}")
    print(f"Status: {order['status']}")
    print(f"Placed at: {order['placed_at']}")
    print(f"Payment method: {order['payment_method']}")
    print(f"Delivery type: {order['delivery_type']}")
    print(f"Delivery pincode: {order['delivery_pincode']}")
    print(f"Promised delivery date: {order['promised_date']}")
    print(f"Order total: ₹{order['total_inr']}")

    order_items = items[items["order_id"] == order_id]

    if not order_items.empty:
        print("\nItems in this order:")
        for _, item in order_items.iterrows():
            print(
                f"- {item['title']} | "
                f"Quantity: {item['qty']} | "
                f"Unit price: ₹{item['unit_price_inr']}"
            )


if __name__ == "__main__":
    lookup_order()

    
def lookup_order_voice(get_voice_input, speak):
    """Look up an order using voice input and spoken responses."""

    speak("Please say your order ID.")
    order_id = get_voice_input().strip()

    matches = orders[orders["order_id"] == order_id]

    if matches.empty:
        speak("Order not found. Please check your order ID.")
        return

    order = matches.iloc[0]
    customer_matches = customers[
        customers["customer_id"] == order["customer_id"]
    ]

    if customer_matches.empty:
        speak("Customer record not found. Please contact support.")
        return

    customer = customer_matches.iloc[0]

    verified = False

    for attempt in range(2):
        speak(
            "For verification, say phone to use the last four digits "
            "of your registered phone number, or say pincode."
        )

        method = get_voice_input().strip().lower()

        if "phone" in method:
            speak("Please say the last four digits of your registered phone.")
            answer = get_voice_input().strip()
            expected = str(customer["phone"]).strip()[-4:]
            verified = (
                len(answer) == 4
                and answer.isdigit()
                and answer == expected
            )

        elif "pincode" in method or "pin code" in method:
            speak("Please say the delivery pincode for this order.")
            answer = get_voice_input().strip()
            expected = str(order["delivery_pincode"]).strip()
            verified = bool(expected) and answer == expected

        else:
            speak("I couldn't understand the verification method.")
            verified = False

        if verified:
            break

        speak("Verification failed.")

        if attempt == 0:
            speak("You have one more attempt.")

    if not verified:
        speak(
            "Verification was unsuccessful. "
            "I cannot share your order details. "
            "Please contact support."
        )
        return

    response = (
        f"Your order status is {order['status']}. "
        f"Your order was placed on {order['placed_at']}. "
        f"Your payment method is {order['payment_method']}. "
        f"Your delivery type is {order['delivery_type']}. "
        f"Your promised delivery date is {order['promised_date']}. "
        f"Your order total is {order['total_inr']} rupees."
    )

    order_items = items[items["order_id"] == order_id]

    if not order_items.empty:
        product_names = [
            str(item["title"])
            for _, item in order_items.iterrows()
        ]
        response += " Your items are: " + ", ".join(product_names) + "."

    speak(response)
    return response

