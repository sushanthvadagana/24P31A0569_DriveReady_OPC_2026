# 🍰 Sweet Crumbs – AI Bakery Assistant

An intelligent bakery order management chatbot built using **LangChain, Groq AI, Python and Google Sheets**. The assistant interacts with customers, calculates prices, checks opening hours, extracts order details and stores customer orders automatically.

## 🚀 Features

- AI-powered customer conversations.
- Automatic cake price calculation.
- Bakery opening hours verification.
- Customer order management using Google Sheets.
- Structured data extraction using Pydantic.
- Order validation and error handling.
- Conversation history and contextual memory.
- English and Telugu language support.
- Agent execution tracing and tool monitoring.
- Standalone 24-hour advance order availability checker.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| LangChain | AI agent development |
| Groq API | Large language model inference |
| GPT-OSS-20B | AI language model |
| Pydantic | Structured output and data validation |
| Google Sheets | Order storage |
| Gspread | Google Sheets integration |
| Google Colab | Development environment |

## 🎂 Bakery Menu

| Item | Price |
|---|---:|
| Plum Cake | ₹500 |
| Chocolate Cake | ₹650 |
| Cupcake | ₹80 |

Eggless versions are available.

## ⚙️ Installation and Setup

1. Open the Python notebook in Google Colab.
2. Install the required dependencies:

    `pip install langchain langchain-groq gspread`

3. Create a Groq API key.
4. Add the API key to Google Colab Secrets with the name `GROQ_API_KEY`.
5. Authenticate your Google account.
6. Run all the notebook cells.

A Google Sheet named **Sweet Crumbs Orders** will be created automatically.

## 🤖 AI Agent Tools

- `get_price()` – Calculates the total price of selected bakery items.
- `is_open()` – Retrieves bakery opening hours.
- `log_order()` – Validates and saves customer orders.
- `check_order_availability()` – Independently checks the 24-hour advance notice requirement.

## 💬 Example Interaction

**Customer:** Are you open on Sunday? How much are two chocolate cakes?

**Assistant:** We are open from 10 AM to 6 PM on Sunday. Two chocolate cakes cost ₹1,300.

**Customer:** I'm Ravi. Book two eggless chocolate cakes for December 24.

**Assistant:** Your order for two eggless chocolate cakes has been saved. Total: ₹1,300.

## 📊 Order Management

Customer orders are stored in Google Sheets with the following fields:

- Customer name
- Menu item
- Quantity
- Pickup date
- Eggless preference
- Total price

## 📚 Learning Outcomes

This project demonstrates:

- Agentic AI fundamentals
- LLM integration
- Prompt engineering
- AI tool calling
- Structured output generation
- Data validation using Pydantic
- Conversation memory
- External service integration
- Agent debugging and execution tracing

## 🔮 Future Enhancements

- Integrate automatic 24-hour order validation into the agent.
- Develop a web-based chatbot interface.
- Add online payment integration.
- Implement order cancellation and modification.
- Add WhatsApp chatbot integration.
- Build an order management dashboard.

## 🎯 Project Objective

The objective of this project is to understand how AI agents can interact with external tools, process natural language requests and automate real-world business operations.

---

⭐ Built as part of a hands-on Agentic AI learning journey.
