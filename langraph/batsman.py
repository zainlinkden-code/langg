from langgraph.graph import StateGraph,START,END
from typing import TypedDict



class BatsmanState(TypedDict):
    runs:int
    balls:int
    fours:int
    sixes:int

    sr:float
    bpb:float
    boundry_percent:float
    summary:str

#function

def calculate_sr(state:BatsmanState) :
    sr =(state["runs"]/state['balls'])/100

    return {'sr':sr}


def calculate_bpb(state:BatsmanState):
    bpb = state['balls']/(state['fours']+state['sixes'])

    return {"bpb":bpb}

def calculate_boundry_percent(state:BatsmanState):
    boundry_percent =   (((state['fours'] *4 ) + (state['sixes'] *6))/state['runs'])*100
   
    return {'boundry_percent':boundry_percent}

def summary(state:BatsmanState):
    summary = f"""
    Strike Rate = {state['sr']} \n
    Balls per Boundry = {state['bpb']} \n
    Boundry percent = {state['boundry_percent']} 
"""
    
    return {'summary':summary}



# nodes 
graph = StateGraph(BatsmanState)
graph.add_node('calculate_sr',calculate_sr)
graph.add_node('calculate_bpb',calculate_bpb)
graph.add_node('calculate_boundry_percent',calculate_boundry_percent)
graph.add_node('summary',summary)

#edges
graph.add_edge(START,"calculate_sr")
graph.add_edge(START,"calculate_bpb")
graph.add_edge(START,"calculate_boundry_percent")

graph.add_edge("calculate_sr","summary")
graph.add_edge("calculate_bpb","summary")
graph.add_edge("calculate_boundry_percent","summary")

graph.add_edge("summary",END)

workflow = graph.compile()

# execute

inital_state = {
        'runs':100,
        'balls':50,
        'fours':6,
        'sixes':4
}

result = workflow.invoke(inital_state)
print(result["summary"])





    
 