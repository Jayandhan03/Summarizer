import streamlit as st
import pandas as pd
import requests
import os
from dotenv import load_dotenv 

load_dotenv()

# Groq API setup
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

# Function to call Groq API
def call_groq_api(prompt):
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "openai/gpt-oss-120b",  # Use a valid Groq model
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "max_tokens": 200
    }
    
    response = requests.post(GROQ_API_URL, headers=headers, json=data)
    if response.status_code == 200:
        # Adjust parsing for the new response structure
        return response.json()["choices"][0]["message"]["content"].strip()
    else:
        st.error(f"Groq API error: {response.status_code} {response.text}")
        return None

# Streamlit UI
st.title("Customer Call Transcript Analyzer")

transcript = st.text_area("Enter Customer Call Transcript:")

if st.button("Analyze"):
    if transcript.strip() == "":
        st.warning("Please enter a transcript.")
    else:
        # Build prompt for summary and sentiment
        prompt = (
            f"Summarize the following customer call in 2-3 sentences, "
            f"and extract the customer's sentiment as Positive, Neutral, or Negative.\n\n"
            f"Transcript:\n{transcript}\n\n"
            f"Format your answer as:\nSummary: <summary>\nSentiment: <sentiment>"
        )

        result = call_groq_api(prompt)
        if result:
            st.subheader("Analysis Result")
            st.text(result)

            # Parse the output
            summary, sentiment = None, None
            for line in result.split("\n"):
                if line.lower().startswith("summary:"):
                    summary = line.split(":", 1)[1].strip()
                elif line.lower().startswith("sentiment:"):
                    sentiment = line.split(":", 1)[1].strip()

            # Save to CSV
            csv_file = "call_analysis.csv"
            df = pd.DataFrame([{
                "Transcript": transcript,
                "Summary": summary,
                "Sentiment": sentiment
            }])
            if os.path.exists(csv_file):
                df.to_csv(csv_file, mode='a', index=False, header=False)
            else:
                df.to_csv(csv_file, index=False)

            st.success(f"Saved analysis to {csv_file}")
