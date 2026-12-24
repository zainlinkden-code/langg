from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
load_dotenv()

prompt = PromptTemplate(
    template='Generate 5 interseting facts about {topic}',
    input_variables=["topic"]
)

model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash",
    timeout=120,
    max_retries=2,
)

parser = StrOutputParser()

chain = prompt | model | parser
result = chain.invoke({'topic':'Agentic AI'})



chain.get_graph().print_ascii()