import streamlit as st
import deepl
import os
import tempfile

# --- 1. Credentials Configuration ---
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
    
    # Change 1: Removed the pre-filled value so it's blank by default
    deepl_auth_key = st.sidebar.text_input(
        "DeepL Pro API Key", 
        value="", 
        type="password",
        help="Paste your DeepL Pro API authentication key here."
    )
    
    source_lang = st.sidebar.selectbox(
        "Source Language",
        options=[None, "EN", "DE", "FR", "ES", "JA"],
        format_func=lambda lang: lang or "Auto-detect",
        help="The language your document is written in. Set this if DeepL detects it wrongly."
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

    # Change 2: Button is always active, but acts as a gatekeeper for the process
    if st.button("Translate Document", type="primary"):
        # Explicit checks before starting the translation process
        if uploaded_file is None:
            st.warning("⚠️ Please upload a document first before clicking translate.")
        elif not deepl_auth_key:
            st.warning("⚠️ Please enter a valid DeepL API Key in the sidebar.")
        else:
            input_path = None
            output_path = None
            try:
                # Initialize the DeepL translator
                translator = deepl.DeepLClient(deepl_auth_key)
                
                with st.spinner("Uploading and translating your document... Please wait."):
                    # Save the uploaded file to a temporary directory
                    with tempfile.NamedTemporaryFile(delete=False, suffix=f"_{uploaded_file.name}") as temp_in:
                        input_path = temp_in.name
                        temp_in.write(uploaded_file.getvalue())
                    
                    # Define a temporary path for the output file
                    output_path = input_path.replace(f"_{uploaded_file.name}", f"_translated_{uploaded_file.name}")

                    # Run DeepL translation
                    translator.translate_document_from_filepath(
                        input_path,
                        output_path,
                        source_lang=source_lang,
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

            except deepl.DeepLException as e:
                st.error(f"An error occurred with the DeepL API: {e}")
            except Exception as e:
                st.error(f"An unexpected error occurred: {e}")
            finally:
                # Always clean up temporary files, even if the translation failed
                for path in (input_path, output_path):
                    if path and os.path.exists(path):
                        os.remove(path)

# --- 5. Application Routing ---
if not st.session_state.logged_in:
    login_screen()
else:
    main_app()
