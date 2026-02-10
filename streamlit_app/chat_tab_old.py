import streamlit as st
from api import main_modules
from utils.chat_history_local import ChatHistory


def apply_chat_tab(user_name: str):
    st.title("Chat Interface")

    # Display session ID
    st.subheader("Session ID")
    session_id = st.text_input("Your Session ID", value="", help="Enter your session ID to retrieve chat history.")

    # Display last 5 chats associated with the session
    st.subheader("Chat History")

    if user_name:
        ch = ChatHistory(session_id=None, user_name=user_name, LLM=None)
        chat_history_files = ch.list_sessions()

        st.write(f"Last 5 chats for {user_name}")

        no_chat = 1
        for file in chat_history_files[:5]:  # Display only the last 5 chats
            st.markdown(f"**Session File {no_chat}:** {file.split('.')[0]}")  # Display file name without extension
            no_chat += 1
            st.divider()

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

            else:
                st.error(f"Failed to get answer: {response.text}")
        except Exception as e:
            st.error(f"An error occurred while asking the question: {str(e)}")