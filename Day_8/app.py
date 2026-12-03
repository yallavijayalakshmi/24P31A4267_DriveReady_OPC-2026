
import logging
import uuid

from langgraph.types import Command
from langgraph.errors import GraphRecursionError


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(message)s",
    handlers=[
        logging.FileHandler("team.log"),
        logging.StreamHandler()
    ]
)

from team import graph


print("=" * 60)
print("       DUKAANMITRA AI - SMART KIRANA ASSISTANT")
print("=" * 60)

print(
    "\nType a customer message, or start with 'Owner:' "
    "for owner requests."
)
print("Type 'quit' to stop the application.")


while True:

    msg = input("\nCustomer / Owner > ").strip()

    if msg.lower() == "quit":
        print("Thank you for using DukaanMitra AI!")
        break

    if not msg:
        print("Bot: Please enter a message.")
        continue

    # Unique conversation ID for each request
    config = {
        "configurable": {
            "thread_id": str(uuid.uuid4())
        },
        "recursion_limit": 15
    }

    try:

        # Start supervisor workflow
        result = graph.invoke(
            {
                "message": msg,
                "done": []
            },
            config
        )

        # Check whether owner approval is required
        if "__interrupt__" in result:

            order = result["__interrupt__"][0].value["order"]

            print("\n" + "=" * 55)
            print("          OWNER APPROVAL REQUIRED")
            print("=" * 55)

            print("Customer       :", order["name"])
            print("Product        :", order["item"])
            print("Quantity       :", order["qty"])
            print("Delivery Date  :", order["date"])
            print("Estimated Total: Rs.", order["total"])

            answer = input(
                "\nApprove this customer order? (yes/no): "
            ).strip()

            # Resume graph after owner's decision
            result = graph.invoke(
                Command(resume=answer),
                config
            )

        print("\nDukaanMitra AI:", result.get(
            "reply",
            "Request processed."
        ))

    except GraphRecursionError:

        print(
            "\nBot: Sorry, the request took longer "
            "than expected. Please try again."
        )

    except Exception:

        logging.getLogger("team").exception(
            "DukaanMitra application error"
        )

        print(
            "\nBot: Sorry, something went wrong. "
            "Please check the application and try again."
        )
