import os
import streamlit as st
from google import genai

# 1. Page Setup
st.set_page_config(page_title="Earnings Call Summarizer", page_icon="📊", layout="wide")
st.title("📊 Institutional Earnings Call Summarizer")

# 2. Securely fetch API key from environment or user input
api_key = os.getenv("GEMINI_API_KEY") or st.sidebar.text_input("Enter Gemini API Key", type="password")

if not api_key:
    st.info("👈 Please enter your Gemini API Key in the sidebar to proceed.")
    st.stop()

client = genai.Client(api_key=api_key)

# 3. The "PE-Firm" Prompt Blueprint
DENSITY_PROMPT = """
You are the world's best stock analyst working at a top-tier Private Equity firm. 
Analyze the attached earnings call transcript and provide a high-density, concise summary. 
Strictly omit pleasantries, safe harbor statements, and generic corporate fluff.

Your output must follow this exact markdown structure:

### 🚀 1. Executive Summary & Core Thesis
* **The Bottom Line:** (2-3 sentences max on the quarter's health and trajectory)
* **Key Growth Drivers:** (Bullet points of what is actually moving the needle)

### 📈 2. Financial Performance & Guidance
* **KPI Metrics:** (Extract revenue, margins, EBITDA, EPS, or relevant SaaS/operational metrics mentioned with YoY/QoQ changes)
* **Forward Guidance:** (Explicit or implicit guidance details for the next quarter/year)

### ⚠️ 3. Macro Headwinds & Operational Risks
* (Identify supply chain issues, inflation impacts, regulatory hurdles, or competitive pressures mentioned by management)

### 🎯 4. High-Density Q&A Breakdown (The Most Important Section)
* **Tough Questions Dodged:** (Identify instances where analysts pressed management on margins, churn, or market share, and management gave vague answers)
* **Sentiment Shifts:** (Note any contrast between management's prepared remarks vs. their tone/clarity during grilling by analysts)

Format everything using bold text for key metrics and numbers. Keep it sharp, analytical, and highly dense.
"""

# 4. File Upload & Processing Logic
uploaded_file = st.file_uploader("Upload Earnings Call Transcript (TXT)", type=["txt"])

if uploaded_file is not None:
    transcript_text = uploaded_file.read().decode("utf-8")
    st.success("Transcript successfully loaded!")
    
    if st.button("Generate High-Density Summary"):
        with st.spinner("Analyzing transcript with PE-grade rigor..."):
            try:
                full_input = f"{DENSITY_PROMPT}\n\n--- TRANSCRIPT START ---\n{transcript_text}\n--- TRANSCRIPT END ---"
                
                response = client.models.generate_content(
                    model="gemini-3.8-flash",
                    contents=full_input,
                )
                
                # Render Results
                st.markdown("---")
                st.header("📋 Institutional Investment Summary")
                st.markdown(response.text)
                
            except Exception as e:
                st.error(f"An error occurred during processing: {e}")
