from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from typing import Literal
from pydantic import BaseModel,Field
load_dotenv()

model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash",
    timeout=120,
    max_retries=2,
)


class Review(BaseModel):
    key_themes:list[str]= Field(description="write down all the key themes discussed in the review")
    summary:str = Field(description="a brief summary of the review")
    sentiment:Literal["pos","neg"] = Field(description="return sentiment of the review  either postive negative and neutral")

structured_model = model.with_structured_output(Review)
result = structured_model.invoke("""food was good but the service was a little late otherwise it was good""")


print(result)