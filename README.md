# YouTube AI Research Agent 🤖🎥

An autonomous, framework-free AI Research Agent that takes a search topic, queries YouTube for relevant videos, extracts top comments to analyze community sentiment, and synthesizes the findings into a comprehensive research brief.

This project is built from scratch in Python to demonstrate how manual tool-calling loops are implemented directly on top of the modern **Google GenAI SDK**.

---

## 🚀 Features
- **Reasoning-Action-Observation (ReAct) Cycle:** Full manual orchestration of the agent reasoning loop.
- **Dual YouTube Client:** Queries the live YouTube Data API v3 if an API key is provided, or seamlessly falls back to a simulated/mock client with built-in dynamic scrapers for instant testing.
- **Google GenAI Native Tool Calling:** Exposes local Python functions directly to `gemini-2.5-flash` using standard Python type annotations and docstrings.
- **Quiet Mode CLI:** Suppress thought cycles and warning outputs to print only the final synthesized audience brief directly to the terminal.

---

## 🛠️ Installation & Setup

### 1. Create and Activate a Virtual Environment
Run the following commands in your terminal:
```bash
# Create a virtual environment
python3 -m venv venv

# Activate on macOS/Linux:
source venv/bin/activate

# Activate on Windows:
venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables
Copy `.env.template` to a new file named `.env`:
```bash
cp .env.template .env
```
Open `.env` and enter your API keys:
```env
GEMINI_API_KEY=your_actual_gemini_api_key
YOUTUBE_API_KEY=your_optional_youtube_api_key
```
> **Note:** If you don't have a YouTube Data API Key, leave the field empty. The application will run in simulation mode with dynamic web scraping, enabling you to test the agent immediately.

---

## 🖥️ How to Run

You can run the program in two different output modes:

### 1. Quiet Mode (Recommended)
Outputs only the final synthesized audience brief and ignores setup banners and agent thought processes.

*   **Interactive Input:**
    ```bash
    python3 main.py -q
    ```
*   **Direct Argument Input:**
    ```bash
    python3 main.py -q "Class 10 English"
    ```

### 2. Verbose Mode
Prints the internal ReAct thought process, tool execution details, and observations as the agent progresses.
```bash
python3 main.py
```

---

## 🧠 LLM and APIs Used

- **LLM (Large Language Model):** `gemini-2.5-flash` via the new `google-genai` SDK.
- **YouTube Integration API:** 
  - **Live Mode:** [YouTube Data API v3](https://developers.google.com/youtube/v3) using the `/search` and `/commentThreads` endpoints.
  - **Simulation Mode:** Fallback dynamic HTML scraper using standard Python libraries to fetch live video names and working URLs without requiring credentials.

---

## ⚠️ Known Limitations

1. **YouTube API Quota:** The YouTube Data API v3 has a default daily quota limit of 10,000 units. A standard search and comment retrieval consumes around 100 units per run.
2. **Comment Scrapes in Simulation Mode**: In simulation mode, comments are simulated programmatically based on the video title. Scraping live comments directly from raw YouTube HTML requires client-side JavaScript execution, which is not supported in the simulation fallback.
3. **Context Length Constraint**: The ReAct loop appends historical thoughts and tool observations. Very long sessions or highly active threads with heavy comment pages may increase token consumption.
