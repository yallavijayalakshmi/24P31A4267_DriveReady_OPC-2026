# 🛒 DukaanMitra AI – Smart Kirana Assistant

## 📌 Project Overview

DukaanMitra AI is an AI-powered Smart Kirana Assistant designed to help small grocery store owners manage customer queries, product information, and customer orders efficiently.

It uses AI agents to understand customer requests, provide product information, search frequently asked questions, process orders, and obtain owner approval before confirming orders.

## 🎯 Objectives

- Automate customer interactions in kirana stores.
- Provide product prices and store timings.
- Answer customer questions using an FAQ knowledge base.
- Collect and process customer orders.
- Obtain owner approval before processing orders.
- Generate order invoices and save customer order records.

## 🛠️ Technologies Used

- Python
- LangChain
- LangGraph
- Groq API
- ChromaDB
- Pydantic
- CSV
- python-dotenv

## ✨ Key Features

### 1. Product Information
Provides product prices and information for available grocery items.

### 2. Store Timings
Answers customer questions about store opening and closing hours.

### 3. FAQ Search
Uses ChromaDB to store and retrieve frequently asked questions and relevant answers.

### 4. AI Sales Agent
Interacts with customers, collects order details, and calculates the estimated order total.

### 5. Owner Approval
Requests owner approval before confirming a customer order.

### 6. Operations Agent
Processes approved orders, saves customer details, and generates an invoice.

### 7. Marketing Agent
Generates short promotional messages for the kirana store.

## 🤖 AI Agent Workflow

1. Customer sends a message.
2. Supervisor analyzes the request.
3. The appropriate AI agent is selected.
4. Sales agent collects customer order details when required.
5. Owner reviews and approves or rejects the order.
6. Operations agent processes approved orders.
7. Customer receives the final response.

## 📂 Project Structure

```text
Day-8/
│
├── tools.py
├── agents.py
├── team.py
├── app.py
├── README.md
├── .env
├── .gitignore
│
└── data/
    ├── chroma/
    └── customer_orders.csv
```

## ⚙️ Installation and Setup

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### Step 2: Navigate to the Project Folder

```bash
cd Day-8
```

### Step 3: Create a Virtual Environment

```bash
python -m venv .venv
```

### Step 4: Activate the Environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```bash
pip install langchain langgraph langchain-groq chromadb python-dotenv pydantic
```

### Step 6: Configure API Key

Create a `.env` file and add your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key
```

Do not upload your `.env` file to GitHub.

### Step 7: Run the Application

```bash
python app.py
```

## 🧪 Sample Input

```text
Hi, I want to buy 5 kg rice.
My name is Ravi.
Delivery date is tomorrow.
```

## 📊 Expected Workflow

- DukaanMitra AI understands the customer request.
- It checks product information and calculates the estimated total.
- It requests owner approval.
- If approved, the order is saved and an invoice is generated.
- If rejected, the customer receives a rejection message.

## 🚀 Future Enhancements

- Multiple kirana store management.
- Supplier management and automatic restocking.
- Low-stock alerts.
- Product expiry tracking.
- CSV-based inventory management.
- Customer order history.
- Web-based dashboard.

## 👩‍💻 Project Information

**Project Name:** DukaanMitra AI – Smart Kirana Assistant

**Workshop:** Drive Ready – AI Agents | One Person Company (OPC) Initiative

**Day:** 8

**Domain:** Retail / Grocery Store Management

**Developed Using:** Python, LangChain, LangGraph, Groq API and ChromaDB

---

*DukaanMitra AI – Making Kirana Store Management Smarter with AI.*