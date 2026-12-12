import os
import json
import streamlit as st
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

# --- Page Setup ---
st.set_page_config(
    page_title="AI Fake News Detector",
    page_icon="🔍",
    layout="centered"
)

st.title("🔍 AI-Based Fake News Detector")
st.caption("Verify news headlines, viral forwards, and articles using AI + live web fact-checking.")

# --- Structured Output Schema ---
class NewsAnalysis(BaseModel):
    verdict: str = Field(
        description="Must be one of: 'Likely Authentic', 'Misleading / Unverified', or 'Likely Fake'"
    )
    credibility_score: int = Field(
        description="Credibility score from 0 (completely fabricated) to 100 (verified authentic)"
    )
    summary: str = Field(
        description="Clear 2-3 sentence explanation of why the claim is authentic, misleading, or fake."
    )
    red_flags: list[str] = Field(
        description="List of manipulation signs, logical fallacies, or missing evidence (empty list if none)."
    )
    verified_facts: list[str] = Field(
        description="Key verified facts or context found from reliable sources."
    )

# --- Sidebar for API Key ---
with st.sidebar:
    st.header("Configuration")
    api_key = st.text_input(
        "Gemini API Key",
        type="password",
        value=os.environ.get("GEMINI_API_KEY", ""),
        help="Get a free API key from Google AI Studio (aistudio.google.com)."
    )
    st.markdown("---")
    st.markdown("**How it works:**")
    st.markdown(
        "1. Analyzes linguistic tone & clickbait patterns.\n"
        "2. Cross-checks claims against live Google Search results.\n"
        "3. Generates a credibility score & evidence breakdown."
    )

# --- Sample Test Cases for Easy Demo ---
st.subheader("Paste News Text or Try a Sample")
sample_choice = st.selectbox(
    "Quick test samples (great for testing & demo video):",
    [
        "-- Write or paste your own text below --",
        "Sample 1 (Fake Viral Claim): BREAKING: NASA confirms Earth will experience 6 days of total darkness next month due to a rare solar storm!",
        "Sample 2 (Authentic News): ISRO successfully launched its reusable launch vehicle landing experiment to test autonomous landing capabilities.",
        "Sample 3 (Misleading Clickbait): Doctors HATE this one weird kitchen spice that completely cures diabetes in 48 hours without medicine!"
    ]
)

default_text = ""
if sample_choice.startswith("Sample"):
    default_text = sample_choice.split(": ", 1)[1]

news_text = st.text_area(
    "News headline, social media post, or article excerpt:",
    value=default_text,
    height=150,
    placeholder="Paste the news claim here..."
)

# --- Analyze Button ---
if st.button("Verify Credibility", type="primary", use_container_width=True):
    if not api_key:
        st.error("Please enter your Gemini API Key in the left sidebar first.")
    elif not news_text.strip():
        st.warning("Please enter some news text or pick a sample above.")
    else:
        with st.spinner("Fact-checking claims and analyzing language patterns..."):
            try:
                client = genai.Client(api_key=api_key)

                prompt = f"""
                You are an expert investigative journalist and fact-checker.
                Analyze the following news claim/article for authenticity and misinformation.
                Use Google Search grounding to verify factual claims against reputable sources.

                News Text:
                \"\"\"{news_text}\"\"\"
                """

                response = client.models.generate_content(
                    model="gemini-3.8-flash",
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=NewsAnalysis,
                        temperature=0.2,
                    ),
                )

                result = json.loads(response.text)
                verdict = result["verdict"]
                score = result["credibility_score"]

                # --- Display Results ---
                st.markdown("---")
                col1, col2 = st.columns([2, 1])

                with col1:
                    if verdict == "Likely Authentic":
                        st.success(f"### Verdict: {verdict}")
                    elif verdict == "Misleading / Unverified":
                        st.warning(f"### Verdict: {verdict}")
                    else:
                        st.error(f"### Verdict: {verdict}")

                with col2:
                    st.metric("Credibility Score", f"{score} / 100")

                st.progress(max(0, min(100, score)))

                st.markdown("#### Explanation")
                st.write(result["summary"])

                col_a, col_b = st.columns(2)
                with col_a:
                    st.markdown("#### 🚩 Red Flags Detected")
                    if result["red_flags"]:
                        for flag in result["red_flags"]:
                            st.markdown(f"- {flag}")
                    else:
                        st.markdown("- No major misinformation red flags found.")

                with col_b:
                    st.markdown("#### ✅ Verified Context")
                    if result["verified_facts"]:
                        for fact in result["verified_facts"]:
                            st.markdown(f"- {fact}")
                    else:
                        st.markdown("- Could not verify with external sources.")

            except Exception as e:
                st.error(f"Error analyzing news: {e}")