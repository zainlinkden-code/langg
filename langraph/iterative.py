from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Literal
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_groq import ChatGroq

load_dotenv()

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    timeout=200,
    max_retries=6,
)

generator_llm = llm
evaluator_llm = llm
optimizer_llm = llm


class TweetEvaluation(BaseModel):
    evaluation: Literal["approved", "needs_improvement"] = Field(..., description="Final evaluation result.")
    feedback: str = Field(..., description="Constructive feedback for the tweet")


structured_evaluator_llm = evaluator_llm.with_structured_output(
    TweetEvaluation, method="json_schema"
)


class TweetState(TypedDict):
    topic: str
    tweet: str
    evaluation: Literal["approved", "needs_improvement"]
    feedback: str
    iteration: int
    max_iteration: int


def generate_tweet(state: TweetState):
    messages = [
        SystemMessage(content="You are a funny and clever Twitter/X influencer."),
        HumanMessage(content=f"""
Write a short, original, and hilarious tweet on the topic: "{state['topic']}".

Rules:
- Do NOT use question-answer format.
- Max 280 characters.
- Use observational humor, irony, sarcasm, or cultural references.
- Think in meme logic, punchlines, or relatable takes.
- Use simple, day to day english
""")
    ]
    response = generator_llm.invoke(messages).content
    return {'tweet': response}


def evaluate_tweet(state: TweetState):
    messages = [
        SystemMessage(content="You are a ruthless, no-laugh-given Twitter critic. You evaluate tweets based on humor, originality, virality, and tweet format."),
        HumanMessage(content=f"""
Evaluate the following tweet:

Tweet: "{state['tweet']}"

Use the criteria below to evaluate the tweet:

1. Originality – Is this fresh, or have you seen it a hundred times before?
2. Humor – Did it genuinely make you smile, laugh, or chuckle?
3. Punchiness – Is it short, sharp, and scroll-stopping?
4. Virality Potential – Would people retweet or share it?
5. Format – Is it a well-formed tweet (not a setup-punchline joke, not a Q&A joke, and under 280 characters)?

Auto-reject if:
- It's written in question-answer format (e.g., "Why did..." or "What happens when...")
- It exceeds 280 characters
- It reads like a traditional setup-punchline joke
- Dont end with generic, throwaway, or deflating lines that weaken the humor

Give your evaluation and one paragraph of feedback.
""")
    ]

    response = None
    for _ in range(3):
        try:
            response = structured_evaluator_llm.invoke(messages)
            break
        except Exception as e:
            print("Evaluator failed, retrying:", e)

    if response is None:
        return {'evaluation': 'approved', 'feedback': 'Evaluator failed; stopping.'}

    return {'evaluation': response.evaluation, 'feedback': response.feedback}


def optimize_tweet(state: TweetState):
    messages = [
        SystemMessage(content="You punch up tweets for virality and humor based on given feedback."),
        HumanMessage(content=f"""
Improve the tweet based on this feedback:
"{state['feedback']}"

Topic: "{state['topic']}"
Original Tweet:
{state['tweet']}

Re-write it as a short, viral-worthy tweet. Avoid Q&A style and stay under 280 characters.
""")
    ]
    response = optimizer_llm.invoke(messages).content
    iteration = state["iteration"] + 1
    return {'tweet': response, 'iteration': iteration}


def route_evaluation(state: TweetState):
    if state['evaluation'] == 'approved' or state['iteration'] >= state['max_iteration']:
        return 'approved'
    return 'needs_improvement'


graph = StateGraph(TweetState)
graph.add_node('generate', generate_tweet)
graph.add_node('evaluate', evaluate_tweet)
graph.add_node('optimize', optimize_tweet)

graph.add_edge(START, 'generate')
graph.add_edge('generate', 'evaluate')
graph.add_conditional_edges('evaluate', route_evaluation,
                            {'approved': END, 'needs_improvement': 'optimize'})
graph.add_edge('optimize', 'evaluate')

workflow = graph.compile()


initial_state = {
    "topic": "sleeping late",
    "iteration": 1,
    "max_iteration": 3,
}

final = dict(initial_state)

for step in workflow.stream(initial_state, stream_mode="updates"):
    for node, update in step.items():
        final.update(update)
        print(f"--- {node.upper()} ---")
        if "tweet" in update:
            print("Tweet:", update["tweet"])
        if "evaluation" in update:
            print("Evaluation:", update["evaluation"])
            print("Feedback:", update["feedback"])
        print()

print("=" * 50)
print("FINAL TWEET:", final["tweet"])
print("Final evaluation:", final["evaluation"])
print("Retries (rewrites):", final["iteration"] - 1)