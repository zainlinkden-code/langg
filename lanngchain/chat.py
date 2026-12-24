from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import streamlit as st
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
load_dotenv()
model = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    timeout=120,
    max_retries=2,
)

st.header("Resarch Tool")

paper_input = st.selectbox(
    "Select Research Paper Name",
    ["Attention Is All You Need", "BERT: Pre-training of Deep Bidirectional Transformers", "GPT-3: Language Models are Few-Shot Learners", "Diffusion Models Beat GANs on Image Synthesis"]
)

style_input = st.selectbox(
    "Select Explanation Style",
    ["Beginner-Friendly", "Technical", "Code-Oriented", "Mathematical"]
)   

length_input = st.selectbox(
    "Select Explanation Length",
    ["Short (1-2 paragraphs)", "Medium (3-5 paragraphs)", "Long (detailed explanation)"]
)


# template

template = PromptTemplate(
      template = """please summrize the research paper titled "{paper_input} with the following specifications:"
      "Explanation Style : {style_input}
      "Explanation Length: {length_input}"
      """,
    input_variables=["paper_input", "style_input","length_input"]
)

promt = template.invoke({
      "paper_input":paper_input,
      "style_input":style_input,
      "length_input":length_input,
})
if st.button("Summarize"):
    st.write("Button clicked, calling model...")
    result = model.invoke(promt)
    st.write("Model returned!")
    st.write(result.content)