# 🍰 Sweet Crumbs – Multi-Agent AI Bakery Assistant

An intelligent multi-agent bakery assistant built using Python, LangChain, LangGraph, Groq AI, ChromaDB and Google Sheets.

The project demonstrates how specialized AI agents can classify customer requests, retrieve business information, process orders and automate customer support.

## 🚀 Features

- AI-powered customer support
- Multi-agent architecture
- Automatic intent classification
- Conditional agent routing
- Cake price calculation
- Opening hours verification
- Order management using Google Sheets
- Structured output using Pydantic
- Retrieval-Augmented Generation (RAG)
- Semantic search using ChromaDB
- Thread-based conversation memory
- LangGraph workflow visualization
- Agent execution tracing
- English and Telugu language support

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Programming language |
| LangChain | AI agent development |
| LangGraph | Multi-agent workflows and memory |
| Groq API | LLM inference |
| GPT-OSS-20B | Language model |
| ChromaDB | Vector database |
| Pydantic | Structured output and validation |
| Google Sheets | Order storage |
| Gspread | Google Sheets integration |
| Google Colab | Development environment |

## 🏗️ Multi-Agent Architecture

```text
             Customer Message
                    |
                    v
            Intent Classifier
                    |
        +-----------+-----------+
        |           |           |
        v           v           v
   Order Agent   FAQ Agent   Other Handler
        |           |           |
        v           v           v
  Google Sheets  ChromaDB    Greeting
  Price Tool     Price Tool  Response
                 Hours Tool
        |           |           |
        +-----------+-----------+
                    |
                    v
             Final Response
```

## 🧠 Intent Classification

The system classifies customer messages into three categories:

| Intent | Description |
|---|---|
| Order | Customers who want to purchase or book cakes |
| FAQ | Questions about prices, timings and bakery policies |
| Other | Greetings or unrelated questions |

LangGraph conditionally routes each request to the appropriate handler.

## 🤖 Specialized Agents

### Order Agent

- Extracts customer order details.
- Checks for missing information.
- Calculates order prices.
- Saves orders in Google Sheets.
- Provides order confirmation.

### FAQ Agent

- Retrieves bakery policies using ChromaDB.
- Answers pricing questions.
- Provides opening hours.
- Handles delivery, payment and cancellation queries.

### Other Handler

- Handles greetings.
- Responds to unrelated requests.
- Guides customers towards supported services.

## 🎂 Bakery Menu

| Item | Price |
|---|---:|
| Plum Cake | ₹500 |
| Chocolate Cake | ₹650 |
| Cupcake | ₹80 |

Eggless versions are available at the same price.

## 🔧 AI Tools

| Tool | Function |
|---|---|
| `get_price()` | Calculates order totals |
| `is_open()` | Checks opening hours |
| `log_order()` | Saves validated orders |
| `search_faq()` | Retrieves relevant bakery policies |
| `check_order_availability()` | Independently checks advance booking requirements |

## 🔍 Retrieval-Augmented Generation (RAG)

ChromaDB stores 17 bakery FAQ entries covering delivery, payments, cancellations, refunds, allergens, customization, discounts, storage and other bakery policies.

The FAQ agent retrieves relevant information through semantic search before generating a response.

## 💾 Conversation Memory

The project demonstrates LangGraph's `InMemorySaver` for maintaining separate customer conversations using thread IDs.

The earlier single-agent implementation supports session-based memory. The final multi-agent workflow demonstrates intent classification and routing independently.

## 📊 LangGraph Workflow

The workflow consists of four nodes:

- `classify`
- `faq`
- `order`
- `other`

The classifier determines customer intent, and conditional edges route the request to the corresponding node.

The project also demonstrates graph compilation, execution streaming and Mermaid workflow visualization.

## ⚙️ Installation

```bash
pip install langchain langchain-groq gspread chromadb langgraph
```

## 🔑 Setup

1. Open the notebook in Google Colab.
2. Create a Groq API key.
3. Store the API key in Colab Secrets as `GROQ_API_KEY`.
4. Authenticate your Google account.
5. Run the notebook cells.
6. Interact with the bakery assistant.

A Google Sheet named `Sweet Crumbs Orders` will be created automatically.

## 💬 Example Interactions

| Customer Message | Selected Handler |
|---|---|
| Book two plum cakes | Order Agent |
| What is your delivery charge? | FAQ Agent |
| Is plum cake nut-free? | FAQ Agent |
| Good morning! | Other Handler |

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
- Multi-Agent Systems
- Intent Classification
- State Management
- Conditional Routing
- LangGraph Nodes and Edges
- Workflow Visualization
- Execution Streaming
- External API Integration

## 🔮 Future Enhancements

- Web-based chatbot interface
- WhatsApp integration
- Online payment processing
- Persistent conversation memory
- Shared memory across specialized agents
- Automatic advance booking validation
- Order cancellation and modification
- Business analytics dashboard

## 🎯 Project Objective

To understand how multiple specialized AI agents, language models, vector databases and external tools can work together to automate real-world business operations using intelligent workflows.

---

⭐ Developed as part of a hands-on Agentic AI learning journey.
