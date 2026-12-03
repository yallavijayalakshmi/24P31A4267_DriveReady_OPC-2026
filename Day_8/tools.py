
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.tools import tool
import chromadb

load_dotenv()

# Initialize Groq LLM
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.2,
    max_retries=3
)

# Kirana product catalogue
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

# Sample store timings - change according to your store
HOURS = {
    "monday": "8:00 AM - 9:00 PM",
    "tuesday": "8:00 AM - 9:00 PM",
    "wednesday": "8:00 AM - 9:00 PM",
    "thursday": "8:00 AM - 9:00 PM",
    "friday": "8:00 AM - 9:00 PM",
    "saturday": "8:00 AM - 9:00 PM",
    "sunday": "9:00 AM - 2:00 PM"
}

# Temporary sample FAQs.
# Replace these with the exact 12 facts from your Day 5 task.
FAQS = {
    "faq1": "We sell rice, sugar, soap, biscuits, oil, dal, milk and salt.",
    "faq2": "Product prices are available from our product catalogue.",
    "faq3": "Customers can ask about product availability.",
    "faq4": "Customers can ask about store opening hours.",
    "faq5": "Restock requests require owner approval.",
    "faq6": "Restock requests can include product quantities.",
    "faq7": "The store maintains a product catalogue.",
    "faq8": "Customers can ask about product prices.",
    "faq9": "Milk is one of the products available in the catalogue.",
    "faq10": "Rice is one of the products available in the catalogue.",
    "faq11": "The store can record restock requests.",
    "faq12": "Supplier orders are not automatically placed."
}

# Persistent ChromaDB storage
client = chromadb.PersistentClient(path="data/chroma")

faq = client.get_or_create_collection(
    name="dukaanmitra_faq"
)

faq.upsert(
    ids=list(FAQS.keys()),
    documents=list(FAQS.values())
)


@tool
def get_product_price(product_name: str) -> str:
    """Get the price of a kirana product."""
    product_name = product_name.lower().strip()

    if product_name not in PRODUCTS:
        return "Product not found in catalogue."

    return f"{product_name.title()} price: Rs. {PRODUCTS[product_name]}"


@tool
def is_store_open(day: str) -> str:
    """Get the store opening and closing hours for a day."""
    day = day.lower().strip()

    if day not in HOURS:
        return "Please provide a valid weekday."

    return f"Store hours on {day.title()}: {HOURS[day]}"


@tool
def search_kirana_faq(question: str) -> str:
    """Search the kirana store FAQ knowledge base."""
    results = faq.query(
        query_texts=[question],
        n_results=3
    )

    documents = results.get("documents", [[]])[0]

    if not documents:
        return "Sorry, no relevant FAQ information found."

    return "\n".join(documents)


DUKAANMITRA_TOOLS = [
    get_product_price,
    is_store_open,
    search_kirana_faq
]

print("DukaanMitra Day 8 tools loaded successfully!")
print("Available products:", list(PRODUCTS.keys()))
print("FAQ count:", faq.count())

def save_customer_order(order: dict) -> None:
    """Save an approved customer order to CSV."""

    os.makedirs("data", exist_ok=True)

    path = "data/customer_orders.csv"

    is_new = not os.path.exists(path)

    fieldnames = [
        "name",
        "item",
        "qty",
        "date",
        "total"
    ]

    with open(path, "a", newline="", encoding="utf-8") as f:

        writer = csv.DictWriter(
            f,
            fieldnames=fieldnames
        )

        if is_new:
            writer.writeheader()

        writer.writerow({
            "name": order["name"],
            "item": order["item"],
            "qty": order["qty"],
            "date": order["date"],
            "total": order["total"]
        })

    print("Customer order saved successfully!")
