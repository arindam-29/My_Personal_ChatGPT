import requests
import streamlit as st

from exception.custom_exception import ProjectCustomException
from setup_tab import apply_tab_settings
from api_tab  import apply_api_settings
from document_tab import apply_document_tab_settings
from vector_tab import apply_vector_tab_settings
import yaml

API_URL = "http://localhost:8080"  # Replace with your actual API URL

# Set page configuration
st.set_page_config(
    page_title="PERSONAL CHATGPT - Assistant to help!",
    page_icon="💬",
    layout="wide"
)

# Login functionality
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "selected_tab" not in st.session_state:
    st.session_state.selected_tab = "Main Page"

if not st.session_state.logged_in:
    st.title("Login")
    user_name = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        # Placeholder for actual authentication logic
        if user_name == "admin" and password == "password":  # Example credentials
            st.session_state.logged_in = True
            st.session_state.selected_tab = "Main Page"  # Redirect to Main Page
            st.success("Login successful! Redirecting to Main Page...")
            st.write(f"Welcome, {user_name}!")
            st.session_state.user_name = user_name
            st.button("Go to Main Page")
        else:
            st.error("Invalid username or password.")
else:
    # Sidebar configuration
    st.sidebar.title("Navigation")
    st.session_state.selected_tab = st.sidebar.radio(
        "Choose a tab:",
        ["Main Page", "Upload Documents", "Update Vector Database", "Setup Models", "API Keys"],
        index=["Main Page", "Upload Documents", "Update Vector Database", "Setup Models", "API Keys"].index(st.session_state.selected_tab)
    )

    if st.session_state.selected_tab == "Main Page":
        # ChatGPT-like interface layout
        st.title("Chat Interface")

        # Display session ID
        st.subheader("Session ID")
        session_id = st.text_input("Your Session ID", value="", help="Enter your session ID to retrieve chat history.")

        # Display last 5 chats associated with the session
        st.subheader("Chat History")
        if session_id:
            # Placeholder for fetching the last 5 chats based on session ID
            st.write("Fetching the last 5 chats for session ID:", session_id)
            last_chats = [
                {"user": "Hi!", "assistant": "Hello! How can I assist you today?"},
                {"user": "What is the weather today?", "assistant": "It’s sunny and 25°C."},
                {"user": "Tell me a joke.", "assistant": "Why don’t skeletons fight each other? They don’t have the guts."},
                {"user": "What’s the capital of France?", "assistant": "The capital of France is Paris."},
                {"user": "Thank you!", "assistant": "You’re welcome!"}
            ]  # Example chat history

            for chat in last_chats:
                st.markdown(f"**You:** {chat['user']}")
                st.markdown(f"**Assistant:** {chat['assistant']}")
                st.divider()
        else:
            st.info("Enter a session ID to view chat history.")

        # Chat input area
        st.subheader("Start a New Chat")
        user_input = st.text_area("Enter your message:", placeholder="Type your message here...")

        if st.button("Send Message"):
            form_data = {"user_name": st.session_state.user_name, "question": user_input, "session_id": session_id}
            try:
                response = requests.post(f"{API_URL}/ask_question", data=form_data)
                if response.status_code == 200:
                    st.success(f"Assistant: {response.json().get('answer', '')}")
                else:
                    st.error(f"Failed to get answer: {response.text}")
            except Exception as e:
                st.error(f"An error occurred while asking the question: {str(e)}")
        
    elif st.session_state.selected_tab == "Upload Documents":
        # Upload documents tab
        user_name = st.session_state.user_name
        apply_document_tab_settings(API_URL, user_name)
    
    elif st.session_state.selected_tab == "Update Vector Database":
        # Update vector database tab
        user_name = st.session_state.user_name           
        apply_vector_tab_settings(API_URL, user_name)

    elif st.session_state.selected_tab == "Setup Models":
        # Setup tab
        apply_tab_settings()

    elif st.session_state.selected_tab == "API Keys":
        # API keys tab
        aws_bucket = apply_tab_settings()
    

    

        