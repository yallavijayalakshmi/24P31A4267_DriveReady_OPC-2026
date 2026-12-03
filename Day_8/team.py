
import json
import logging

from typing import Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver

from tools import llm
from agents import (
    sales,
    marketing,
    owner_approval,
    operations,
    decline
)


log = logging.getLogger("team")


# Shared state between all agents
class TeamState(TypedDict, total=False):
    message: str
    reply: str
    order: dict
    approved: bool
    invoice: str
    post: str
    done: list
    next: str


# Supervisor decision structure
class Decision(BaseModel):
    next: Literal[
        "marketing",
        "sales",
        "operations",
        "FINISH"
    ]

    reason: str = Field(
        description="One short reason"
    )


# Supervisor instructions
SUPERVISOR_PROMPT = """
You manage the DukaanMitra AI kirana store team.
Choose which agent should work next.

- marketing: The STORE OWNER asks for a social media
  post, product promotion, advertisement or offer.
  Owner messages usually start with "Owner:".

- sales: A CUSTOMER asks about product prices,
  product availability, store timings, FAQs,
  or wants to place an order.

- operations: A complete customer order exists
  (has_order is true) and has not been processed.
  The order must go through owner approval first.

- FINISH: The request has been fully handled.

Each worker acts at most once per request.
Do not send an incomplete order to operations.
"""


# Structured-output supervisor
decider = llm.with_structured_output(Decision)


def supervisor(state: TeamState) -> dict:

    done = state.get("done", [])

    # Stop after an approval decision has been made
    if "approved" in state:
        nxt, why = "FINISH", "Order approval handled"

    # Stop after marketing creates a post
    elif "marketing" in done:
        nxt, why = "FINISH", "Marketing post drafted"

    # Stop after answering a customer question
    elif "sales" in done and not state.get("order"):
        nxt, why = "FINISH", "Customer question answered"

    else:

        summary = {
            "message": state["message"],
            "done": done,
            "has_order": "order" in state
        }

        decision = decider.invoke([
            ("system", SUPERVISOR_PROMPT),
            ("human", json.dumps(summary))
        ])

        nxt = decision.next
        why = decision.reason

    log.info(
        "DukaanMitra supervisor -> %s (%s)",
        nxt,
        why
    )

    return {"next": nxt}


# Routing function
def route(state: TeamState) -> str:
    return state["next"]


# Owner approval routing
def after_approval(state: TeamState) -> str:

    return (
        "operations"
        if state["approved"]
        else "decline"
    )


# Create LangGraph workflow
builder = StateGraph(TeamState)


# Register all agents
for name, fn in [
    ("supervisor", supervisor),
    ("sales", sales),
    ("marketing", marketing),
    ("owner_approval", owner_approval),
    ("operations", operations),
    ("decline", decline)
]:
    builder.add_node(name, fn)


# Starting point
builder.add_edge(START, "supervisor")


# Supervisor decides the next agent
builder.add_conditional_edges(
    "supervisor",
    route,
    {
        "sales": "sales",
        "marketing": "marketing",
        "operations": "owner_approval",
        "FINISH": END
    }
)


# Owner approval workflow
builder.add_conditional_edges(
    "owner_approval",
    after_approval,
    {
        "operations": "operations",
        "decline": "decline"
    }
)


# Agents report back to supervisor
for name in [
    "sales",
    "marketing",
    "operations",
    "decline"
]:
    builder.add_edge(name, "supervisor")


# Compile the graph
graph = builder.compile(
    checkpointer=InMemorySaver()
)


print("DukaanMitra Day 8 Team Graph created successfully!")
