import requests
import streamlit as st

from api import main_modules
from exception.custom_exception import ProjectCustomException
from api import main_modules
from streamlit_app.chat_tab import apply_chat_tab
from setup_tab import apply_tab_settings
from api_tab  import apply_api_settings
from document_tab import apply_document_tab_settings
from vector_tab import apply_vector_tab_settings
import yaml
import asyncio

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
        user_name = st.session_state.user_name
        apply_chat_tab(user_name)

        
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
        # aws_bucket = apply_tab_settings()
        apply_api_settings()
    

    

        