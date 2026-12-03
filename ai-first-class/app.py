
import uuid

from langgraph.types import Command
from graph import graph


print("=" * 55)
print("       DUKAANMITRA AI - SMART KIRANA ASSISTANT")
print("=" * 55)

while True:

    msg = input("\nStore Owner (or 'quit'): ").strip()

    if msg.lower() == "quit":
        print("Thank you for using DukaanMitra AI!")
        break

    if not msg:
        print("Bot: Please enter a message.")
        continue

    config = {
        "configurable": {
            "thread_id": str(uuid.uuid4())
        }
    }

    try:
        result = graph.invoke(
            {"message": msg},
            config=config
        )

        # Check for owner approval
        if "__interrupt__" in result:

            request = result["__interrupt__"][0].value["request"]

            print("\n" + "=" * 55)
            print("          RESTOCK APPROVAL REQUIRED")
            print("=" * 55)

            print("Product        :", request["product_name"])
            print("Quantity       :", request["qty"])
            print("Supplier       :", request["supplier"])
            print("Required Date  :", request["required_date"])
            print("Estimated Cost : Rs.", request["estimated_total"])

            answer = input("\nApprove this request? (yes/no): ").strip()

            result = graph.invoke(
                Command(resume=answer),
                config=config
            )

        print("\nDukaanMitra AI:", result["reply"])

    except Exception as e:

        print("\nBot: Sorry, I couldn't process your request.")
        print("Please check the product name and quantity.")
        print("Error:", e)
