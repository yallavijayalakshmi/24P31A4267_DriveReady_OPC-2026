
import logging
from typing import Literal, Optional

from pydantic import BaseModel, Field
from langchain.agents import create_agent
from langgraph.types import interrupt

from tools import (
    llm,
    PRODUCTS,
    get_product_price,
    is_store_open,
    search_kirana_faq,
    save_customer_order
)

log = logging.getLogger("team")


# Customer order details
class Order(BaseModel):
    name: str = Field(description="Customer's first name")

    item: Literal[
        "rice", "sugar", "soap", "biscuits",
        "oil", "dal", "milk", "salt"
    ] = Field(description="Kirana product name")

    qty: int = Field(description="Order quantity", ge=1)

    date: str = Field(
        description="Requested delivery date as the customer said it"
    )


class OrderCheck(BaseModel):
    complete: bool = Field(
        description="True only if customer name, product, quantity and delivery date are ALL provided"
    )

    order: Optional[Order] = Field(
        default=None,
        description="Fill only when the order is complete"
    )


# SALES AGENT
SALES_PROMPT = """
You are the Sales and Customer Support Agent for DukaanMitra AI,
a smart kirana store assistant.

Use get_product_price, is_store_open and search_kirana_faq.
Never guess product prices, store timings or store policies.

If a customer wants to place an order, collect:
1. Customer name
2. Product name
3. Quantity
4. Requested delivery date

Ask the customer for any missing information.

When the order is complete, calculate the total using
the available product prices and tell the customer
that the store owner must approve the order.

Keep responses simple and under 60 words.
"""

sales_agent = create_agent(
    model=llm,
    tools=[
        get_product_price,
        is_store_open,
        search_kirana_faq
    ],
    system_prompt=SALES_PROMPT
)

checker = llm.with_structured_output(OrderCheck)


def sales(state: dict) -> dict:

    result = sales_agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": state["message"]
            }
        ]
    })

    update = {
        "reply": result["messages"][-1].content,
        "done": state.get("done", []) + ["sales"]
    }

    check = checker.invoke(state["message"])

    if check.complete and check.order:

        order = check.order.model_dump()

        order["total"] = (
            PRODUCTS[order["item"]] * order["qty"]
        )

        update["order"] = order

    log.info("sales: order=%s", update.get("order"))

    return update


# MARKETING AGENT
def marketing(state: dict) -> dict:

    post = llm.invoke([
        (
            "system",
            """
            You write short, attractive social media posts
            for DukaanMitra AI, a kirana store.

            Write Instagram and WhatsApp promotional content.
            Keep it under 40 words.
            Never invent product prices, discounts or offers
            that the owner has not provided.
            """
        ),
        ("human", state["message"])
    ]).content

    log.info("marketing: promotional post drafted")

    return {
        "post": post,
        "reply": "Draft promotional post for your review:\n" + post,
        "done": state.get("done", []) + ["marketing"]
    }


# OWNER APPROVAL AGENT
def owner_approval(state: dict) -> dict:

    decision = interrupt({
        "question": "Do you approve this customer order?",
        "order": state["order"]
    })

    approved = (
        str(decision).strip().lower() in ("yes", "y")
    )

    log.info("owner_approval: approved=%s", approved)

    return {
        "approved": approved
    }


# OPERATIONS AGENT
def operations(state: dict) -> dict:

    order = state["order"]

    save_customer_order(order)

    invoice = (
        f"INVOICE - DukaanMitra AI\n"
        f"Customer: {order['name']}\n"
        f"Product: {order['item']}\n"
        f"Quantity: {order['qty']}\n"
        f"Delivery Date: {order['date']}\n"
        f"Total: Rs. {order['total']}"
    )

    log.info(
        "operations: order saved, total Rs. %s",
        order["total"]
    )

    return {
        "invoice": invoice,
        "reply": f"Order confirmed, {order['name']}!\n{invoice}",
        "done": state.get("done", []) + ["operations"]
    }


# DECLINE AGENT
def decline(state: dict) -> dict:

    log.info("decline: owner rejected the order")

    return {
        "reply": (
            "Sorry, your order could not be confirmed. "
            "The store owner has not approved this order."
        ),
        "done": state.get("done", []) + ["decline"]
    }
