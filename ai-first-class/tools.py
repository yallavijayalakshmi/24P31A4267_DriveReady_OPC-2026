
import csv
import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

# Initialize Groq LLM
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.2,
    max_retries=3
)

# DukaanMitra AI Product Catalogue
PRODUCTS = {
    "rice": 60,
    "sugar": 45,
    "soap": 35,
    "biscuits": 10,
    "oil": 150,
    "dal": 120,
    "milk": 30,
    "salt": 25
}


def save_restock_request(
    request: dict,
    path: str = "data/restock_requests.csv"
) -> None:
    """Save an approved restock request to CSV."""

    os.makedirs("data", exist_ok=True)

    is_new = not os.path.exists(path)

    fieldnames = [
        "product_name",
        "quantity",
        "supplier",
        "required_date",
        "status"
    ]

    with open(path, "a", newline="", encoding="utf-8") as f:

        writer = csv.DictWriter(
            f,
            fieldnames=fieldnames
        )

        if is_new:
            writer.writeheader()

        writer.writerow(request)


def calculate_product_cost(
    product_name: str,
    quantity: int
) -> str:
    """Calculate the total cost of a kirana product."""

    product_name = product_name.lower().strip()

    if product_name not in PRODUCTS:
        return "Product not found in catalogue."

    if quantity < 1:
        return "Quantity must be at least 1."

    total = PRODUCTS[product_name] * quantity

    return f"Total cost: Rs. {total:.2f}"


print("DukaanMitra tools loaded successfully!")
print("Available products:", list(PRODUCTS.keys()))
