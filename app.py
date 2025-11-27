import os
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load environment variables from .env file
load_dotenv()

# --- 1. CONFIGURATION ---
try:
    # Client will automatically pick up the GEMINI_API_KEY from os.environ
    client = genai.Client()
    GEMINI_AVAILABLE = True
except Exception as e:
    st.error(f"Error initializing Gemini client: {e}")
    st.warning("Please ensure your GEMINI_API_KEY is set correctly in the .env file.")
    GEMINI_AVAILABLE = False


def generate_documentation(code_snippet: str, language: str, doc_style: str):
    """
    Calls the Gemini API to generate documentation for a given code snippet.
    """
    # Define a system instruction for reliable, high-quality documentation
    system_instruction = (
        f"You are an expert software documentation generator. Analyze the user's code snippet. "
        f"Your output must be a clean, comprehensive, and ready-to-use docstring/comment in the "
        f"'{doc_style}' format, suitable for the '{language}' language. "
        f"The documentation must include a description, all parameters, their types, and the return value."
        f"Do not include any surrounding text, explanations, or code fences outside of the generated docstring/comment."
    )

    # User prompt containing the code to be documented
    user_prompt = f"Generate documentation for the following {language} code snippet:\n\n---\n{code_snippet}\n---"

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction
            )
        )
        return response.text
    except Exception as e:
        st.error(f"Gemini API Error: {e}")
        return None

# --- 2. STREAMLIT UI ---

st.set_page_config(
    page_title="Gemini Doc Generator",
    page_icon="✍️",
    layout="wide"
)

st.title("✍️  Code Documentation Generator")

if GEMINI_AVAILABLE:
    # --- Sidebar for Settings ---
    st.sidebar.header("Documentation Settings")
    
    language = st.sidebar.selectbox(
        "Select Code Language",
        ["Python", "JavaScript", "TypeScript", "Java", "Go", "Rust"],
        index=0
    )
    
    # Doc style options based on common languages
    doc_style_options = {
        "Python": ["Google Style", "NumPy Style", "reStructuredText (reST)"],
        "JavaScript": ["JSDoc", "TSDoc"],
        "TypeScript": ["TSDoc"],
        "Java": ["Javadoc"],
        "Go": ["GoDoc"],
        "Rust": ["Rustdoc"]
    }
    
    doc_style = st.sidebar.selectbox(
        "Select Documentation Style",
        doc_style_options.get(language, ["Standard Commenting"])
    )

    st.sidebar.markdown("---")
    st.sidebar.info("Model: **gemini-2.5-flash**")
    
    # --- Main App Area ---
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Input Code Snippet")
        code_input = st.text_area(
            "Paste your code here",
            height=300,
            value="""
def calculate_area(length, width):
    # Calculates the area of a rectangle
    return length * width
"""
        )
        
        generate_button = st.button("Generate Documentation", type="primary", use_container_width=True)

    with col2:
        st.subheader("Generated Documentation")
        
        # Initialize doc output area
        doc_output = st.empty()
        
        if generate_button and code_input:
            with st.spinner("Generating documentation with Gemini..."):
                generated_text = generate_documentation(code_input, language, doc_style)
                
                if generated_text:
                    # Display the generated documentation
                    doc_output.code(generated_text, language=language.lower())
                else:
                    doc_output.error("Failed to generate documentation. Check API status and logs.")
        elif not code_input and generate_button:
            doc_output.warning("Please paste a code snippet to begin.")
else:
    st.error("Application is not configured correctly. Please check the API Key in the `.env` file.")