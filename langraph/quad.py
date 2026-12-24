from langgraph.graph import StateGraph,START,END
from typing import TypedDict,Literal


class QuadState(TypedDict):
    a:int
    b:int
    c:int

    equation:str
    discriminant:float
    result:str

    #func
  def show_equation(state: QuadState):
    equation = f'{state["a"]}x² + {state["b"]}x + {state["c"]} = 0'
    return {'equation': equation}


def calculate_dis(state: QuadState):
    discriminant = state['b']**2 - (4 * state['a'] * state['c'])
    return {'discriminant': discriminant}

graph = StateGraph(QuadState)
graph.add_node('show_equation',show_equation)
graph.add_node('calculate_dis',calculate_dis)


graph.add_edge(START,'show_equation')
graph.add_edge('show_equation','calculate_dis')
graph.add_edge('calculate_dis',END)

workflow = graph.compile()
