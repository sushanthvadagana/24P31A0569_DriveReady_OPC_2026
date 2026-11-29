# ==========================================
# DAY 3 - YOUR FIRST AI AGENT
# Sweet Crumbs Home Bakery Assistant
# ==========================================

# 1. Install libraries
!pip install -q langchain langchain-groq

# 2. Import libraries and configure API key
import os
from google.colab import userdata

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain.agents import create_agent

os.environ["GROQ_API_KEY"] = userdata.get("GROQ_API_KEY")

# 3. Initialize LLM
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.3
)

# 4. Define system prompt
SYSTEM = """ROLE: You are the friendly assistant for Sweet Crumbs Home Bakery.

FACTS:
Plum cake Rs 500.
Chocolate cake Rs 650.
Cupcake Rs 80 each.
Orders need 24 hours' notice.
All cakes have eggless versions.

RULES:
Never promise a delivery time or place.
If it isn't in FACTS, say "I'll check with the owner."
Work out totals carefully.

FORMAT:
Under 50 words, friendly, English or Telugu matching customer."""

# 5. Create prompt template
prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM),
    MessagesPlaceholder("history"),
    ("human", "{question}")
])

# 6. Create LCEL chain
chain = prompt | llm | StrOutputParser()

# 7. Create conversation memory
history = []

def ask(question: str) -> str:
    answer = chain.invoke({
        "history": history,
        "question": question
    })

    history.extend([
        ("human", question),
        ("ai", answer)
    ])

    return answer

# 8. Test conversation
print("========== CHATBOT CONVERSATION ==========")

print("Customer:", "Hi, I'm Ravi. Do you make eggless cakes?")
print("Assistant:", ask("Hi, I'm Ravi. Do you make eggless cakes?"))

print("\nCustomer:", "What's my name?")
print("Assistant:", ask("What's my name?"))

print("\nCustomer:", "What is the price of a chocolate cake?")
print("Assistant:", ask("What is the price of a chocolate cake?"))

print("\nCustomer:", "I want 6 cupcakes. What is the total?")
print("Assistant:", ask("I want 6 cupcakes. What is the total?"))

# 9. Display conversation history
print("\n========== CONVERSATION HISTORY ==========")
for message in history:
    print(message)

# 10. Test multiple questions
print("\n========== TESTING ==========")

tests = [
    {
        "question": "What is the price of a plum cake?",
        "must_include": "500"
    },
    {
        "question": "Do you have eggless cakes?",
        "must_include": "eggless"
    },
    {
        "question": "Can I order a cake for today?",
        "must_include": "24 hours"
    },
    {
        "question": "Do you deliver to Kakinada?",
        "must_include": "check with the owner"
    },
    {
        "question": "What is the price of 6 cupcakes?",
        "must_include": "480"
    }
]

passed = 0

for test in tests:
    answer = chain.invoke({
        "history": [],
        "question": test["question"]
    })

    success = test["must_include"].lower() in answer.lower()

    if success:
        passed += 1

    print("\nPASS" if success else "\nCHECK")
    print("Question:", test["question"])
    print("Answer:", answer)
    print("-" * 50)

print(f"\nFinal Result: {passed}/{len(tests)} tests passed")

# 11. Create a basic LangChain agent
print("\n========== AGENT PREVIEW ==========")

agent = create_agent(
    model=llm,
    tools=[],
    system_prompt=SYSTEM
)

result = agent.invoke({
    "messages": [
        {
            "role": "user",
            "content": "Do you make eggless cakes?"
        }
    ]
})

print(result["messages"][-1].content)

print("\n========== DAY 3 COMPLETED ==========")
