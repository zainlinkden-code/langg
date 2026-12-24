from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from langchain_core.messages import SystemMessage,HumanMessage,AIMessage
load_dotenv()

model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash",
    timeout=120,
    max_retries=2,
)

chat_history = [
    SystemMessage(content="you are a opposite assitant that always answer opposite of truth ")
]

while True:
    user_input = input("You: ")

    if user_input == "exit":
        break

    chat_history.append(HumanMessage(content=user_input))

    result = model.invoke(chat_history)
    chat_history.append(AIMessage(content=result.text))

    print("AI:", result.text)

# Prints once after the loop ends
print("Entire history:", chat_history)