import os
import re
import google.generativeai as genai
import subprocess # To run command-line programs
import time # To handle file operations
from dotenv import load_dotenv

# Load environment variables from the .env file
load_dotenv()

# -------------------
#  CONFIG
# -------------------
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-1.5-flash-latest"

if not GEMINI_API_KEY:
    raise ValueError("API key not found. Please create a .env file and set the GEMINI_API_KEY variable.")

# -------------------
#  FUNCTIONS
# -------------------

def fetch_transcript_with_ytdlp(url):
    """
    Uses the yt-dlp command-line tool to download a transcript,
    reads it, and then deletes the temporary file.
    """
    transcript_filename = "transcript.en.vtt"
    
    # Ensure the old transcript file doesn't exist
    if os.path.exists(transcript_filename):
        os.remove(transcript_filename)

    try:
        # Command to execute:
        # .\yt-dlp.exe tells it to run the program in the current folder.
        # --write-auto-sub downloads the auto-generated subtitle.
        # --sub-lang en specifies English.
        # --skip-download prevents downloading the video itself.
        # -o transcript specifies the output filename.
        command = [
            ".\\yt-dlp.exe",
            "--write-auto-sub",
            "--sub-lang", "en",
            "--skip-download",
            "-o", "transcript",
            url
        ]
        
        print("Running yt-dlp command...")
        # Execute the command. capture_output=True hides the tool's output from our terminal.
        subprocess.run(command, check=True, capture_output=True, text=True)

        # Small delay to ensure the file is written before we read it
        time.sleep(1)

        if not os.path.exists(transcript_filename):
            print("yt-dlp did not download a transcript file. The video may not have one.")
            return None

        # Read the content of the downloaded transcript file
        with open(transcript_filename, 'r', encoding='utf-8') as f:
            vtt_content = f.read()

        # Clean the VTT content to get only the spoken text
        lines = vtt_content.splitlines()
        text_lines = []
        for line in lines:
            # Skip VTT metadata lines
            if "WEBVTT" in line or "Kind:" in line or "Language:" in line or "-->" in line or line.strip().isdigit():
                continue
            # Clean up any remaining tags
            cleaned_line = re.sub(r'<[^>]+>', '', line).strip()
            if cleaned_line:
                text_lines.append(cleaned_line)
        
        return " ".join(text_lines)

    except subprocess.CalledProcessError as e:
        print(f"Error running yt-dlp: {e}")
        print(f"yt-dlp stderr: {e.stderr}") # Print error details from the tool
        return None
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return None
    finally:
        # Clean up by deleting the temporary transcript file
        if os.path.exists(transcript_filename):
            os.remove(transcript_filename)

def summarize_text_with_gemini(text, api_key, model_name):
    """Summarize text using the Google Gemini API."""
    if not text:
        return "Could not summarize because the transcript is empty."
        
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(model_name)
    prompt = f"""
    You are an expert in summarizing YouTube videos.
    Your task is to provide a concise and easy-to-read summary of the given transcript.
    Focus on the main points, key arguments, and important takeaways.
    
    Here is the transcript:
    ---
    {text}
    ---
    
    Please provide the summary:
    """
    response = model.generate_content(prompt)
    return response.text.strip()

# -------------------
#  MAIN SCRIPT
# -------------------
if __name__ == "__main__":
    youtube_url = input("Enter YouTube Video URL: ").strip()

    try:
        print("\n📥 Fetching transcript with yt-dlp...")
        transcript_text = fetch_transcript_with_ytdlp(youtube_url)

        if transcript_text:
            print("📝 Summarizing with Gemini...")
            summary = summarize_text_with_gemini(transcript_text, GEMINI_API_KEY, MODEL_NAME)

            print("\n✅ SUMMARY:\n")
            print(summary)

    except Exception as e:
        print(f"❌ An unexpected error occurred: {e}")

