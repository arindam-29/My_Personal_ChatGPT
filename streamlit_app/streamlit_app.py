import streamlit as st
from setup_tab import apply_tab_settings
from api_tab  import apply_api_settings
import yaml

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
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        # Placeholder for actual authentication logic
        if username == "admin" and password == "password":  # Example credentials
            st.session_state.logged_in = True
            st.session_state.selected_tab = "Main Page"  # Redirect to Main Page
            st.success("Login successful! Redirecting to Main Page...")
            # st.rerun()
            st.button("Go to Main Page")
        else:
            st.error("Invalid username or password.")
else:
    # Sidebar configuration
    st.sidebar.title("Navigation")
    st.session_state.selected_tab = st.sidebar.radio(
        "Choose a tab:",
        ["Main Page", "Add Documents", "Setup", "API Keys"],
        index=["Main Page", "Add Documents", "Setup", "API Keys"].index(st.session_state.selected_tab)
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
            if user_input.strip():
                st.success("Message sent!")
                # Placeholder for sending the message to the backend
                st.write("You:", user_input)
                st.write("Assistant:", "[Response from the assistant]")  # Placeholder for assistant's response
            else:
                st.error("Please enter a message before sending.")
    elif st.session_state.selected_tab == "Add Documents":
        # Add documents tab
        st.title("Add Documents")
        st.markdown("Upload documents to save in S3 and add them to the vector database.")

        # Upload documents
        st.subheader("Upload your documents")
        uploaded_files = st.file_uploader(
            "Drag and drop files here", type=["pdf", "docx", "txt"], accept_multiple_files=True
        )

        if st.button("Upload Documents"):
            if uploaded_files:
                st.success(f"Uploaded {len(uploaded_files)} documents successfully!")
                # Placeholder for actual upload logic
                st.write("Processing your documents...")
            else:
                st.error("Please upload at least one document.")
    elif st.session_state.selected_tab == "API Keys":
        apply_api_settings()
    
    elif st.session_state.selected_tab == "Setup":
        apply_tab_settings()
    

        