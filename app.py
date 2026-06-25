import streamlit as st
import google.generativeai as genai
import PyPDF2
import os

# Configure the page
st.set_page_config(
    page_title="Gemini AI Chat",
    page_icon="✨",
    layout="centered"
)

# Sidebar for API key and settings
with st.sidebar:
    st.title("🔑 Settings")
    api_key = st.text_input("Enter your Gemini API Key", 
                          type="password",
                          value=os.getenv("GEMINI_API_KEY", ""))
    
    # File upload
    st.subheader("Document Upload")
    uploaded_file = st.file_uploader("Upload a PDF file (Max 10MB)", type="pdf")
    
    # Model parameters
    st.subheader("Model Parameters")
    temperature = st.slider("Creativity", 0.0, 1.0, 0.7, 0.1)
    max_tokens = st.slider("Max Response Length", 100, 2000, 500, 100)

# Constants
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
MAX_INPUT_LENGTH = 10000

# Main app
def extract_text_from_pdf(file) -> str:
    """Extract text from PDF file with validation"""
    try:
        # Validate file size
        if hasattr(file, 'size') and file.size > MAX_FILE_SIZE:
            st.error(f"File too large. Maximum size is {MAX_FILE_SIZE / (1024*1024):.0f}MB")
            return ""
        
        # Validate PDF file signature (magic bytes)
        file.seek(0)
        header = file.read(4)
        file.seek(0)
        if header != b'%PDF':
            st.error("Invalid file format. Please upload a valid PDF file.")
            return ""
        
        pdf_reader = PyPDF2.PdfReader(file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        return text.strip()
    except Exception as e:
        st.error("Error reading PDF file. Please ensure it's a valid PDF.")
        return ""

def main():
    st.title("💬 Gemini AI Chat")
    st.caption("A simple chat interface powered by Google's Gemini AI")
    
    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {"role": "assistant", "content": "Hello! I'm your AI assistant. How can I help you today?"}
        ]

    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Process PDF if uploaded
    pdf_text = ""
    if uploaded_file is not None:
        with st.spinner("Processing PDF..."):
            pdf_text = extract_text_from_pdf(uploaded_file)
            if pdf_text:
                st.session_state.messages.append({"role": "assistant", "content": f"I've processed your PDF file: {uploaded_file.name}. You can now ask questions about it!"})
    
    # Chat input
    if prompt := st.chat_input("Type your message here..."):
        # Validate input length
        if len(prompt) > MAX_INPUT_LENGTH:
            st.error(f"Input too long. Maximum length is {MAX_INPUT_LENGTH} characters.")
            prompt = prompt[:MAX_INPUT_LENGTH]
        
        # Add PDF context if available
        if pdf_text:
            prompt = f"Document content:\n{pdf_text}\n\nUser question: {prompt}"
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generate AI response
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            full_response = ""
            
            try:
                if not api_key:
                    raise ValueError("Please enter your Gemini API key in the sidebar.")
                
                # Configure the Gemini API
                genai.configure(api_key=api_key)
                
                # Create the model
                model = genai.GenerativeModel('gemini-2.5-flash-lite')
                
                # Generate response
                response = model.generate_content(
                    prompt,
                    generation_config={
                        "temperature": temperature,
                        "max_output_tokens": max_tokens,
                    },
                    stream=True
                )
                
                # Stream the response
                for chunk in response:
                    if hasattr(chunk, 'text'):
                        full_response += chunk.text
                        message_placeholder.markdown(full_response + "▌")
                
                message_placeholder.markdown(full_response)
                
            except ValueError as e:
                st.error(str(e))
                full_response = "I'm sorry, I encountered an error. Please check your API key and try again."
            except Exception as e:
                st.error("An error occurred while processing your request. Please try again.")
                full_response = "I'm sorry, I encountered an error. Please try again."
        
            # Add assistant response to chat history
            st.session_state.messages.append({"role": "assistant", "content": full_response})

if __name__ == "__main__":
    main()
