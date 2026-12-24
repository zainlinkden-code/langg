from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver
from dotenv import load_dotenv
#state
load_dotenv()

class ChatState(TypedDict):

    messages: Annotated[list[BaseMessage], add_messages]


llm = model = ChatGoogleGenerativeAI(
    model="gemini-3.6-flash",
    timeout=120,
    max_retries=2,
)

# func
def chat_node(state: ChatState):

    # take user query from state
    messages = state['messages']

    # send to llm
    response = llm.invoke(messages)

    # response store state
    return {'messages': [response]}

#graph
graph = StateGraph(ChatState)
checkpointer = MemorySaver()
# add nodes
graph.add_node('chat_node', chat_node)
graph.add_edge(START,"chat_node")
graph.add_edge("chat_node",END)

chatbot= graph.compile(checkpointer=checkpointer)

#inital state

initial_state={
    'messages':[HumanMessage(content="What is the capital of India")]
}

#loop
#loop
thread_id = '1'
config = {'configurable': {'thread_id': thread_id}}

while True:
    user_message = input('Type here: ')
    print('User', user_message)

    if user_message.strip().lower() in ['exit', 'quit', 'bye']:
        break

    response = chatbot.invoke(
        {'messages': [HumanMessage(content=user_message)]},
        config=config
    )
    print('AI', response['messages'][-1].text)