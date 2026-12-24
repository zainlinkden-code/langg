from langgraph.graph import StateGraph,START,END
from typing import TypedDict
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash",
    timeout=120,
    max_retries=2,
)
#create state
class LLMstate(TypedDict):
    question:str
    answer:str

#define functions


def llm_qa(state:LLMstate) -> LLMstate:
    question = state["question"]
    prompt =f"Änswer the following question {question}"
    answer = model.invoke(prompt).content
    state["answer"] = answer
    return state



#create our graph
graph = StateGraph(LLMstate)
#add nodes
graph.add_node("llm_qa",llm_qa  )

#add edges
graph.add_edge(START,"llm_qa")
graph.add_edge("llm_qa",END)

#compile
workflow = graph.compile()

#execute

inital_state = {"question": "How far is moon from earth"}
final_state = workflow.invoke(inital_state)
print(final_state)