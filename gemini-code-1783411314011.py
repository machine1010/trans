import streamlit as st
import deepl
import os
import tempfile

# --- 1. Credentials Configuration ---
# Valid credentials for the login screen
VALID_USERNAME = "admin"
VALID_PASSWORD = "SuperSecretPassword123"

# --- 2. Session State Initialization ---
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# --- 3. Login Screen Function ---
def login_screen():
    st.title("🔒 Secure DeepL Document Translator")
    st.subheader("Please log in to continue")
    
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submit_button = st.form_submit_button("Log In")
        
        if submit_button:
            if username == VALID_USERNAME and password == VALID_PASSWORD:
                st.session_state.logged_in = True
                st.success("Login successful!")
                st.rerun()
            else:
                st.error("Invalid username or password.")

# --- 4. Main Application Function ---
def main_app():
    st.title("🌐 DeepL Document Translator")
    st.write("Upload a document, and DeepL will translate it while preserving its formatting.")
    
    # --- Sidebar Configuration Inputs ---
    st.sidebar.title("Settings")
    
    # Dynamic Input for the DeepL API Key
    deepl_auth_key = st.sidebar.text_input(
        "DeepL Pro API Key", 
        value="caa9b2c2-1c96-4f3f-a235-0f572f42e0c7", # Pre-filled with your current key
        type="password",
        help="Paste your DeepL Pro API authentication key here."
    )
    
    target_lang = st.sidebar.selectbox(
        "Target Language",
        options=["EN-US", "EN-GB", "DE", "FR", "ES", "JA"],
        index=0,
        help="EN-US = American English, EN-GB = British English"
    )
    
    if st.sidebar.button("Log Out"):
        st.session_state.logged_in = False
        st.rerun()

    # --- Main Screen File Interface ---
    uploaded_file = st.file_uploader("Choose a document (PDF, DOCX, PPTX, etc.)", type=["pdf", "docx", "pptx", "txt"])

    if uploaded_file is not None:
        if st.button("Translate Document", type="primary"):
            # Check if the user emptied the API Key input field
            if not deepl_auth_key:
                st.error("Please enter a valid DeepL API Key in the sidebar.")
                return

            try:
                # Initialize the DeepL translator with the dynamic input key
                translator = deepl.Translator(deepl_auth_key)
                
                with st.spinner("Uploading and translating your document... Please wait."):
                    # Save the uploaded file to a temporary directory
                    with tempfile.NamedTemporaryFile(delete=False, suffix=f"_{uploaded_file.name}") as temp_in:
                        temp_in.write(uploaded_file.read())
                        input_path = temp_in.name
                    
                    # Define a temporary path for the output file
                    output_path = input_path.replace(f"_{uploaded_file.name}", f"_translated_{uploaded_file.name}")

                    # Run DeepL translation
                    translator.translate_document_from_filepath(
                        input_path,
                        output_path,
                        target_lang=target_lang
                    )
                
                st.success("Translation completed successfully!")
                
                # Provide a download button for the translated file
                with open(output_path, "rb") as temp_out:
                    st.download_button(
                        label="📥 Download Translated Document",
                        data=temp_out.read(),
                        file_name=f"translated_{uploaded_file.name}",
                        mime="application/octet-stream"
                    )
                
                # Clean up temporary files
                os.remove(input_path)
                os.remove(output_path)

            except deepl.DeepLException as e:
                st.error(f"An error occurred with the DeepL API: {e}")
            except Exception as e:
                st.error(f"An unexpected error occurred: {e}")

# --- 5. Application Routing ---
if not st.session_state.logged_in:
    login_screen()
else:
    main_app()