# 🔍 AI-Based Fake News Detector

**Tier 1 – Problem Statement 03 (GDGoC NSEC)**

An AI-powered fact-checking web application that evaluates news headlines, viral social media forwards, and articles to detect misinformation and generate a transparent credibility report.

## 🚀 Features
- **AI Claim Verification:** Evaluates claims against factual knowledge and logical plausibility.
- **Credibility Scoring (0–100):** Quantifies trustworthiness alongside a clear verdict (`Likely Authentic`, `Misleading / Unverified`, or `Likely Fake`).
- **Explainable Analysis:** Highlights linguistic red flags (sensationalism, miracle claims, missing sources) and lists verified facts.

## 🛠️ Tech Stack
- **Frontend & UI:** Streamlit (Python)
- **AI & Structured Output:** Google GenAI SDK (`gemini-3.8-flash` with Pydantic schema validation)

## ⚙️ How to Run Locally
1. Clone this repository:
   ```bash
   git clone <your-github-repo-url>
   cd fake-news-detector
