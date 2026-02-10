import streamlit as st
import requests
import json
from api import main_modules
from logger import GLOBAL_LOGGER as logger
from exception.custom_exception import ProjectCustomException
from utils.config_loader import load_config
from utils.S3_operations import S3Operations

def apply_vector_tab_settings(API_URL, user_name):
    config = load_config().get('AWS-S3', {})
    aws_bucket = config.get("bucket_name", "personal-chatgpt-s3-bucket")
    preindex_folder_name = config.get("preindex_folder_name", "preindex")

    st.title("Create/Update Vector Database")
    st.markdown("Create Embeddings for your documents.")
    st.write(f"User Name : {user_name}")
    st.write(f"S3 Bucket : {aws_bucket}/{preindex_folder_name}/......")

    # List files in S3 bucket
    st.subheader("List of Files ready for Vectorization")
    try:
        s3_ops = S3Operations()
        files = s3_ops.list_files(bucket_name=aws_bucket, prefix=f"{preindex_folder_name}/{user_name}/")
        if files:
            for file in files:
                st.write(f"{aws_bucket}/{file}")
        else:
            st.info("No documents found in S3 bucket.")
    except Exception as e:
        st.error(f"An error occurred while listing files: {str(e)}")
        logger.error(f"An error occurred while listing files: {str(e)}")
        raise ProjectCustomException(f"An error occurred while listing files: {str(e)}")


    if st.button("Initialize Vector Database"):
        try:
            # response = requests.post(f"{API_URL}/initialize_vector_db", data={"user_name": user_name})
            # if response.status_code == 200:
            #     st.success(response.json()['message'])
            
            response = main_modules.initialize_vector_db(user_name)
            if response:
                st.success(response.get('message', 'Vector database initialized successfully.'))
            
            else:
                st.error(f"Failed to initialize vector database: {response.text}")
        except Exception as e:
            st.error(f"An error occurred: {str(e)}")
            logger.error(f"An error occurred while initializing vector database: {str(e)}")
            raise ProjectCustomException(f"An error occurred while initializing vector database: {str(e)}")            
