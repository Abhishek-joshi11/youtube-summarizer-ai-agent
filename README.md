# 🤖 AI YouTube Video Summarizer

An AI-powered web application built with Python and Streamlit that takes any YouTube video URL and generates a concise summary using Google's Gemini API.

![App Screenshot](https://i.imgur.com/YOUR_SCREENSHOT_ID.png)  <!-- Optional: Add a screenshot of your app later -->

---

## ✨ Features

- **Web-Based UI:** Easy-to-use interface built with Streamlit.
- **AI-Powered Summaries:** Leverages the Gemini 1.5 Flash model for fast and accurate summarization.
- **Works with Any Video:** Fetches transcripts for any public YouTube video, including Shorts.
- **PDF Downloads:** Save and share the generated summary as a downloadable PDF file.
- **Secure API Key Handling:** Uses a `.env` file to keep your API key safe.

---

## 🛠️ Tech Stack

- **Backend:** Python
- **AI Model:** Google Gemini API (`gemini-1.5-flash-latest`)
- **Web Framework:** Streamlit
- **Transcript Fetching:** `yt-dlp`
- **PDF Generation:** `fpdf`

---

## 🚀 Setup and Installation

Follow these steps to get the project running on your local machine.

### 1. Prerequisites

- Python 3.8 or higher
- The `yt-dlp.exe` file in the root of the project folder. You can download it from the [official releases page](https://github.com/yt-dlp/yt-dlp/releases/latest).

### 2. Clone the Repository

```bash
git clone [https://github.com/YOUR_USERNAME/youtube-summarizer-ai.git](https://github.com/YOUR_USERNAME/youtube-summarizer-ai.git)
cd youtube-summarizer-ai