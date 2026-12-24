from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

load_dotenv()

llm = ChatGroq(model="openai/gpt-oss-120b")

@tool
def get_weather(city: str) -> str:
    """Gets the current weather for a given city."""
    weather_data = {
        "karachi": "32°C and sunny ☀️",
        "lahore": "28°C and cloudy ⛅",
        "islamabad": "22°C and rainy 🌧️",
    }
    city = city.lower()
    return f"Weather in {city}: {weather_data.get(city, 'City not found!')}"

@tool
def get_restaurant(city: str) -> str:
    """Gets the best restaurant in a given city."""
    restaurants = {
        "karachi": "BBQ Tonight 🍖",
        "lahore": "Butt Karahi 🍛",
        "islamabad": "Monal Restaurant 🏔️",
    }
    city = city.lower()
    return f"Best restaurant in {city}: {restaurants.get(city, 'No restaurant found!')}"

# Give agent BOTH tools
agent = create_react_agent(llm, tools=[get_weather, get_restaurant])

while True:
    user_input = input("You: ")
    if user_input == "quit":
        break
    
    response = agent.invoke({
        "messages": [("human", user_input)]
    })
    
    print("AI:", response["messages"][-1].content)