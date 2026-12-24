from langgraph.graph import StateGraph,START,END
from typing import TypedDict,Annotated
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel,Field
import operator

essay = """
The Quiet Power of Habits

Most people think big achievements come from big moments: a sudden burst of
inspiration, a lucky break, or a single heroic effort. In reality, most
success is built from small actions repeated every day. A habit is a tiny
decision that, once automated, no longer needs willpower.

Consider someone who reads ten pages every night. It feels like nothing at
first, but over a year that adds up to more than three thousand pages, or
roughly a dozen books. The same logic applies to exercise, saving money, or
learning a new skill. Progress is slow and almost invisible, but it compounds.

Habits also shape identity. When you keep a promise to yourself day after day,
you start to see yourself as a disciplined person, and that belief makes the
next action easier. The reverse is also true: small bad habits quietly pull a
person in the wrong direction.

The lesson is simple. Don't wait for motivation, and don't aim for perfection.
Start small, stay consistent, and let time do the heavy lifting."""
load_dotenv()

model = ChatGoogleGenerativeAI(
    model="gemini-3 .8-flash",
    timeout=120,
    max_retries=2,
)

class EvaluationSchema(BaseModel):

    feedback:str = Field(description="detialed Feedback for t   xhe essay")
    score:int = Field(description="Score out of 10",ge=0,le=10)


structured_model = model.with_structured_output(EvaluationSchema)





class UPSCState(TypedDict):
      essay:str
      language_feedback:str
      analysis_feedback:str
      clarity_feedback:str
      overall_feedback:str
      individual_scores: Annotated[list[int],operator.add]
      avg_score:float
#func

def evaluate_language(state:UPSCState):
   prompt = f'Evaluate the language quality of the following essay and provide a feedback score out of 10 \n {state["essay"]} '
   output = structured_model.invoke(prompt)
   return {'language_feedback': output.feedback,'individual_scores': [output.score]
}

def evaluate_analysis(state:UPSCState):
   prompt = f'Evaluate the depth of analysis of the following essay and provide a feedback score out of 10 \n {state["essay"]} '
   output = structured_model.invoke(prompt)
   return {'analysis_feedback': output.feedback,'individual_scores': [output.score]
}


def evaluate_thought(state:UPSCState):
   prompt = f'Evaluate the clarity of thought of the following essay and provide a feedback score out of 10 \n {state["essay"]} '
   output = structured_model.invoke(prompt)
   return {'clarity_feedback': output.feedback,'individual_scores': [output.score]
}

def final_evaluation(state:UPSCState):
    #summary feedback
     prompt = f'Based on the following feedbacks create a summirized feedback \n langauge feedback -{state["language_feedback"]} \n depth of analysis feedback - {state["analysis_feedback"]} \n clarity of thought feedback -{state["clarity_feedback"]}'
     overall_feedback = model.invoke(prompt).text
    # calc avg
     avg_score = sum(state['individual_scores'])/len(state['individual_scores'])
     return {'overall_feedback':overall_feedback,'avg_score':avg_score}
#graph

graph = StateGraph(UPSCState)

#nodes
graph.add_node('evaluate_language',evaluate_language)
graph.add_node('evaluate_analysis',evaluate_analysis)
graph.add_node('evaluate_thought',evaluate_thought)
graph.add_node('final_evaluation',final_evaluation)
#edges

graph.add_edge(START,'evaluate_language')
graph.add_edge(START,'evaluate_analysis')
graph.add_edge(START,'evaluate_thought')

graph.add_edge('evaluate_language','final_evaluation')
graph.add_edge('evaluate_analysis','final_evaluation')
graph.add_edge('evaluate_thought','final_evaluation')

graph.add_edge('final_evaluation',END)

workflow = graph.compile()

initial_state={
    'essay':essay
}

result = workflow.invoke(initial_state)

print(result['overall_feedback'])
print(result['individual_scores'])
print(result['avg_score'])