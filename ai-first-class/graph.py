
import json
from typing import Literal
from typing_extensions import TypedDict

from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt

from tools import llm, PRODUCTS, save_restock_request


# 1. Restock Request Structure
class RestockRequest(BaseModel):
    """Restock request extracted from the store owner's message."""

    product_name: Literal[
        "rice", "sugar", "soap", "biscuits",
        "oil", "dal", "milk", "salt"
    ]

    qty: int = Field(ge=1)

    supplier: str = Field(
        description="Supplier name, or Not specified"
    )

    required_date: str = Field(
        description="Required delivery date, or Not specified"
    )


# 2. Define Graph State
class DukaanMitraState(TypedDict, total=False):
    message: str
    order: dict
    approved: bool
    reply: str


# 3. Extract Request Details Using Groq
extractor = llm.bind(
    response_format={"type": "json_object"}
)


def extract_request(message: str) -> RestockRequest:

    response = extractor.invoke([
        (
            "system",
            """
            You are DukaanMitra AI, a kirana store assistant.

            Extract the restock request from the owner's message.

            Return valid JSON with:
            product_name, qty, supplier, required_date.

            Allowed products:
            rice, sugar, soap, biscuits, oil, dal, milk, salt.

            Do not invent supplier names or dates.
            If supplier or date is missing, use "Not specified".
            If quantity is missing, do not assume a quantity.
            """
        ),
        ("human", message)
    ])

    data = json.loads(response.content)

    return RestockRequest.model_validate(data)


# 4. Sales Node - Prepare Restock Request
def sales(state: DukaanMitraState) -> dict:

    request = extract_request(state["message"])

    product = request.product_name

    total = PRODUCTS[product] * request.qty

    return {
        "order": {
            "product_name": product,
            "qty": request.qty,
            "supplier": request.supplier,
            "required_date": request.required_date,
            "estimated_total": total
        }
    }


# 5. Owner Approval Node
def owner_approval(state: DukaanMitraState) -> dict:

    decision = interrupt({
        "question": "Do you approve this restock request?",
        "request": state["order"]
    })

    return {
        "approved": str(decision).strip().lower() in ("yes", "y")
    }


# 6. Operations Node - Save Approved Request
def operations(state: DukaanMitraState) -> dict:

    request = state["order"]

    save_restock_request({
        "product_name": request["product_name"],
        "quantity": request["qty"],
        "supplier": request["supplier"],
        "required_date": request["required_date"],
        "status": "Pending"
    })

    return {
        "reply": (
            f"Restock request recorded successfully! "
            f"{request['qty']} units of {request['product_name']}. "
            f"Supplier: {request['supplier']}. "
            f"Estimated cost: Rs. {request['estimated_total']}. "
            f"Status: Pending. No supplier order has been placed."
        )
    }


# 7. Decline Node
def decline(state: DukaanMitraState) -> dict:

    return {
        "reply": (
            "Restock request was not approved. "
            "No request has been saved."
        )
    }


# 8. Conditional Routing
def after_approval(state: DukaanMitraState) -> str:

    if state["approved"]:
        return "operations"

    return "decline"


# 9. Build LangGraph Workflow
builder = StateGraph(DukaanMitraState)

builder.add_node("sales", sales)
builder.add_node("owner_approval", owner_approval)
builder.add_node("operations", operations)
builder.add_node("decline", decline)

builder.add_edge(START, "sales")
builder.add_edge("sales", "owner_approval")

builder.add_conditional_edges(
    "owner_approval",
    after_approval,
    {
        "operations": "operations",
        "decline": "decline"
    }
)

builder.add_edge("operations", END)
builder.add_edge("decline", END)


# 10. Compile Graph with Memory
graph = builder.compile(
    checkpointer=InMemorySaver()
)

print("DukaanMitra AI Graph created successfully!")
