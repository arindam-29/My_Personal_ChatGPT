import streamlit as st
from api import main_modules
from utils.chat_history_local import ChatHistory
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage

def apply_chat_tab(user_name: str):
    st.title("Chat Interface")

    # Display session ID
    st.subheader("Session ID")
    session_id = st.text_input("Your Session ID", value="", help="Enter your session ID to retrieve chat history.")

    # Display last 5 chats associated with the session
    st.subheader("Chat History")

    if user_name:
        ch = ChatHistory(user_name=user_name)
        chat_history_files = ch.list_sessions()

        st.write(f"Last 5 chats for {user_name}")

        no_chat = 1
        for file in chat_history_files[:5]:  # Display only the last 5 chats
            file_name = file.split('.')[0]  # Extract file name without extension
            if st.button(f"Open {file_name}"):
                try:
                    chat_history = ch.load_history(session_id=file_name)
                    chat_content = [{"type": "human" if isinstance(msg, HumanMessage) else "ai", "content": msg.content} for msg in chat_history]
                    formatted_chats = [f"You: {chat['content']}" if chat['type'] == 'human' else f"Assistant: {chat['content']}" for chat in chat_content]
                    st.text_area(f"Chat History - {file_name}", value='\n'.join(formatted_chats), height=200)
                except Exception as e:
                    st.error(f"Failed to load chat history: {str(e)}")
            no_chat += 1
            # st.divider()

    else:
        st.info("Enter a session ID to view chat history.")

    # Chat input area
    st.subheader("Start a New Chat")
    user_input = st.text_area("Enter your message:", placeholder="Type your message here...")

    if st.button("Send Message"):
        form_data = {"user_name": st.session_state.user_name, "question": user_input, "session_id": None}
        try:
            
            response = main_modules.ask_question(
                user_name=st.session_state.user_name,
                question=user_input,
                session_id=session_id)
            
            if response:
                st.success(f"Assistant: {response.get('answer', '')}")

        except Exception as e:
            st.error(f"An error occurred while asking the question: {str(e)}")