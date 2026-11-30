# 🍰 Sweet Crumbs – Agentic AI Bakery Assistant

An intelligent bakery assistant developed using LangChain, Groq AI, ChromaDB and Google Sheets. This project demonstrates how AI agents can automate customer interactions, manage orders, retrieve business information and maintain conversation memory.

## 🚀 Features

- AI-powered customer support.
- Automatic price calculation.
- Bakery opening hours verification.
- Order storage using Google Sheets.
- Structured output using Pydantic.
- Customer order validation.
- Retrieval-Augmented Generation (RAG).
- Semantic FAQ search using ChromaDB.
- Thread-based conversation memory.
- Multiple customer conversation support.
- Agent execution tracing.
- English and Telugu language support.
- Error handling.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Programming language |
| LangChain | AI agent development |
| LangGraph | Conversation memory |
| Groq API | LLM inference |
| GPT-OSS-20B | Language model |
| ChromaDB | Vector database and semantic search |
| Pydantic | Data validation |
| Google Sheets | Order management |
| Gspread | Google Sheets integration |
| Google Colab | Development environment |

## 🎂 Bakery Menu

| Item | Price |
|---|---:|
| Plum Cake | ₹500 |
| Chocolate Cake | ₹650 |
| Cupcake | ₹80 |

Eggless versions are available at the same price.

## 🤖 Agent Tools

- `get_price()` – Calculates the total order price.
- `is_open()` – Checks bakery opening hours.
- `log_order()` – Validates and stores customer orders.
- `search_faq()` – Retrieves relevant bakery policies using semantic search.
- `check_order_availability()` – Independently checks the 24-hour advance notice requirement.

## 🧠 Retrieval-Augmented Generation (RAG)

ChromaDB stores bakery policies and frequently asked questions related to:

- Delivery and delivery charges.
- Payment methods.
- Cancellation and refunds.
- Cake customization.
- Ingredients and allergens.
- Storage instructions.
- Eggless options.
- Advance booking requirements.
- Discounts and pickup timings.

The AI retrieves relevant information from the vector database before answering policy-related customer questions.

## 💾 Conversation Memory

LangGraph's `InMemorySaver` maintains separate conversation histories using unique thread IDs.

This enables the assistant to remember previous customer interactions while keeping different customer conversations separate during the running session.

## 🏗️ System Architecture

```text
Customer Message
       |
       v
LangChain AI Agent
       |
       v
Groq LLM (GPT-OSS-20B)
       |
       v
Tool Selection
       |
       +-- Price Calculation
       +-- Opening Hours
       +-- Google Sheets Orders
       +-- ChromaDB FAQ Search
       |
       v
Customer Response
```

## ⚙️ Installation

Install the required dependencies:

```bash
pip install langchain langchain-groq gspread chromadb
```

## 🔑 Setup

1. Open the notebook in Google Colab.
2. Generate a Groq API key.
3. Add the API key to Colab Secrets as `GROQ_API_KEY`.
4. Authenticate your Google account.
5. Execute the notebook cells.
6. Start interacting with the bakery assistant.

A Google Sheet named `Sweet Crumbs Orders` is automatically created by the setup code.

## 💬 Example Interaction

**Customer:** How much are two chocolate cakes?

**Assistant:** Two chocolate cakes cost ₹1,300.

**Customer:** Do you deliver?

**Assistant:** We deliver within 5 km. Delivery costs ₹50 and is free for orders above ₹1,000.

**Customer:** Does plum cake contain nuts?

**Assistant:** Yes, plum cake contains nuts and dried fruit.

## 📊 Order Management

Customer orders are stored in Google Sheets with the following fields:

- Customer name
- Item
- Quantity
- Pickup date
- Eggless preference
- Total price

## 📚 Concepts Learned

- Agentic AI
- Large Language Models
- Prompt Engineering
- Tool Calling
- Structured Outputs
- Pydantic Validation
- Retrieval-Augmented Generation
- Vector Databases
- Embeddings
- Semantic Search
- Conversation Memory
- Thread Management
- External API Integration
- Agent Debugging and Tracing

## 🔮 Future Enhancements

- Web-based chatbot interface.
- WhatsApp integration.
- Online payment integration.
- Persistent customer memory.
- Order cancellation and modification.
- Automatic enforcement of advance booking requirements.
- Improved tool naming and validation.
- Business analytics dashboard.

## 🎯 Project Objective

The objective of this project is to understand how intelligent AI agents combine language models, external tools, vector databases and conversation memory to automate real-world business operations.

---

⭐ Developed as part of a hands-on Agentic AI learning journey.
