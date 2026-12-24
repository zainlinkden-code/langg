from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableParallel
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel,Field
from typing  import Literal
load_dotenv()

model  = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash",
    timeout=120,
    max_retries=2,
)

parser = StrOutputParser()

class Feedback(BaseModel):
    sentiment: Literal['positive','negative']=Field(description='Give the sentiment of the feedback')
parser2 = PydanticOutputParser(pydantic_object=Feedback)
prompt1 = PromptTemplate(
    template='Classify the sentiment following feedback into positive or negative \n {feedback} \n {format_instructions}',
    input_variables=["feedback"]
    partial_variables={"format_instructions":parser2.get_format_instructions()}
    
)


classifier_chain = prompt1 | model | parser2