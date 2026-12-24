import streamlit as st
from backendbot import chatbot ,get_all_thread_ids
from langchain_core.messages import HumanMessage
import uuid

#utility functions

def generate_thread_id():
    thread_id = uuid.uuid4()
    return thread_id    

def resetchat():
    thread_id = generate_thread_id()
    st.session_state["thread_id"]=thread_id
    addthread(st.session_state[ "thread_id"])
    st.session_state['message_history']=[]
     

def addthread(thread_id):
    if thread_id not in  st.session_state['chat_threads']:
       st.session_state["chat_threads"].append(thread_id)

def load_conv(thread_id):
    state = chatbot.get_state(config={"configurable": {"thread_id": thread_id}})
    return state.values.get("messages", [])
   

#session setup
if 'message_history' not in st.session_state:
     st.session_state["message_history"] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()


if 'chat_threads' not in st.session_state:
     st.session_state["chat_threads"] = get_all_thread_ids()


addthread(st.session_state["thread_id"])

config = {'configurable': {'thread_id': st.session_state['thread_id']},
"metadata":{
    "thread_id":st.session_state["thread_id"]
},
"run_name":"chat_turn"} 

# sidebar ui

st.sidebar.title("Langraph Chatbot")
if st.sidebar.button("New Chat"):
        resetchat()

st.sidebar.header("My Conversations")
for thread_id in st.session_state["chat_threads"]:
   if st.sidebar.button(thread_id):
       st.session_state["thread_id"] = thread_id
messages =  load_conv(thread_id)

temp_messages= []
for message in messages:
    role = "user" if isinstance(message, HumanMessage) else "assistant"
    temp_messages.append({"role": role, "content": message.content})


st.session_state['message_history'] = temp_messages
for message in st.session_state["message_history"]:
     with st.chat_message(message['role']):
          st.text(message['content'])

user_message = st.chat_input("Type here")

if user_message:
     st.session_state["message_history"].append({'role':'user','content':user_message})
     with st.chat_message('user'):
          st.text(user_message)

    
    #  st.session_state["message_history"].append({'role':'assistant','content':ai_message})
     with st.chat_message('assistant'):
      ai_message =  st.write_stream(
        message_chunk.text for message_chunk,metadata in
         chatbot.stream(
             {'messages':[HumanMessage(user_message)]},
             config=config,
             stream_mode = 'messages'
         )
      )
      st.session_state["message_history"].append({'role':'assistant','content':ai_message})
      