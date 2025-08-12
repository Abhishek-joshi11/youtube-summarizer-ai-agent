import os
import re
import streamlit as st
import subprocess
import time
import google.generativeai as genai
from dotenv import load_dotenv
from fpdf import FPDF

# --- SETUP AND CONFIG ---
# Load environment variables from the .env file
load_dotenv()

# Configure the Gemini API key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    st.error("API key not found. Please create a .env file and set the GEMINI_API_KEY variable.")
    st.stop()
    
genai.configure(api_key=GEMINI_API_KEY)
MODEL_NAME = "gemini-1.5-flash-latest"


# --- CORE FUNCTIONS ---

def fetch_transcript_with_ytdlp(url):
    """
    Uses yt-dlp to download a transcript, reads it, and cleans up.
    Returns the transcript text or None if it fails.
    """
    transcript_filename = f"transcript_{int(time.time())}.en.vtt"
    
    try:
        command = [
            ".\\yt-dlp.exe",
            "--write-auto-sub",
            "--sub-lang", "en",
            "--skip-download",
            "-o", transcript_filename.replace('.en.vtt', ''),
            url
        ]
        
        subprocess.run(command, check=True, capture_output=True, text=True, encoding='utf-8')

        if not os.path.exists(transcript_filename):
            st.warning("yt-dlp did not download a transcript. The video may not have one or it might be in a different language.")
            return None

        with open(transcript_filename, 'r', encoding='utf-8') as f:
            vtt_content = f.read()

        lines = vtt_content.splitlines()
        text_lines = []
        for line in lines:
            if "WEBVTT" in line or "Kind:" in line or "Language:" in line or "-->" in line or line.strip().isdigit():
                continue
            cleaned_line = re.sub(r'<[^>]+>', '', line).strip()
            if cleaned_line:
                text_lines.append(cleaned_line)
        
        return " ".join(text_lines)

    except subprocess.CalledProcessError as e:
        st.error(f"Error running yt-dlp. The video may be unavailable or have restrictions.")
        st.code(e.stderr)
        return None
    except Exception as e:
        st.error(f"An unexpected error occurred during transcript fetching: {e}")
        return None
    finally:
        if os.path.exists(transcript_filename):
            os.remove(transcript_filename)

def summarize_text_with_gemini(text):
    """Summarize text using the Google Gemini API."""
    if not text or not text.strip():
        return "Could not summarize because the transcript is empty."
        
    model = genai.GenerativeModel(MODEL_NAME)
    prompt = f"""
    You are an expert in creating concise, easy-to-read summaries of YouTube videos.
    Based on the following transcript, provide a summary that captures the main points,
    key arguments, and important takeaways. Structure the summary with a clear title
    and well-organized paragraphs.

    Transcript:
    ---
    {text}
    ---
    
    Summary:
    """
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        st.error(f"An error occurred during summarization with the Gemini API: {e}")
        return None

def create_pdf(text):
    """Creates a PDF file from the summary text and returns it as bytes."""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    
    # Encode text to latin-1, replacing characters that can't be encoded
    # This is a simple way to handle potential unicode errors in FPDF
    encoded_text = text.encode('latin-1', 'replace').decode('latin-1')
    
    pdf.multi_cell(0, 10, encoded_text)
    
    # Return PDF as bytes
    return pdf.output(dest='S').encode('latin-1')


# --- STREAMLIT UI ---

st.set_page_config(page_title="YouTube Summarizer", page_icon="📝", layout="wide")

st.title("🤖 AI YouTube Video Summarizer")
st.write("Paste a YouTube video URL below, and I'll give you a concise summary.")

# Initialize session state to hold the summary
if 'summary' not in st.session_state:
    st.session_state.summary = ""

url_input = st.text_input("Enter YouTube URL:", key="url_input")

if st.button("Generate Summary", key="generate_button"):
    if url_input:
        with st.spinner("Fetching transcript and summarizing... This may take a moment."):
            transcript = fetch_transcript_with_ytdlp(url_input)
            if transcript:
                summary_text = summarize_text_with_gemini(transcript)
                if summary_text:
                    st.session_state.summary = summary_text
                else:
                    st.session_state.summary = "" # Clear previous summary on error
            else:
                st.session_state.summary = "" # Clear previous summary on error
    else:
        st.warning("Please enter a YouTube URL.")

# Display the summary if it exists in the session state
if st.session_state.summary:
    st.subheader("✅ Summary")
    st.markdown(st.session_state.summary)
    
    # Create the PDF in memory
    pdf_bytes = create_pdf(st.session_state.summary)
    
    # Add a download button for the PDF
    st.download_button(
        label="Download Summary as PDF",
        data=pdf_bytes,
        file_name="youtube_summary.pdf",
        mime="application/pdf"
    )

