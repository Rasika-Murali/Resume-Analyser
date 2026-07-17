# Resume-Analyser

# 📄 AI Resume Analyzer

An intelligent **AI-powered Resume Analyzer** built with **Streamlit** that compares a resume against a job description using **TF-IDF** and **Cosine Similarity** to generate an ATS match score, identify skill gaps, and provide actionable improvement suggestions.

## 🚀 Features

- 📄 Upload PDF resumes
- 🎯 ATS Match Score using TF-IDF + Cosine Similarity
- 🛠️ Skill Gap Analysis
- 📊 Interactive Visualizations with Plotly
- 📝 Automatic Resume Summary
- 💡 Resume Improvement Suggestions
- 📈 Resume Statistics (Word Count & Reading Time)
- 🎨 Clean and Responsive Streamlit UI

---

## 📷 Demo


Example:
<img width="1600" height="853" alt="WhatsApp Image 2026-07-16 at 9 09 08 PM" src="https://github.com/user-attachments/assets/0260558e-eb4a-4e3a-97d8-d386ef8a086f" />

```
assets/demo.png
```

---

## 🏗️ Project Structure

```
AI-Resume-Analyzer/
│
├── app.py                 # Streamlit application
├── analyzer.py            # Resume analysis engine
├── charts.py              # Plotly charts
├── utils.py               # PDF parsing & helper functions
├── style.css              # Custom styling
├── requirements.txt       # Dependencies
│
└── README.md
```

---

## ⚙️ How It Works

### 1. Upload Resume

- Accepts PDF resumes
- Extracts readable text using **pdfplumber**

### 2. Paste Job Description

Paste the complete job description for better analysis.

### 3. Resume Analysis

The application performs:

- Text Cleaning
- TF-IDF Vectorization
- Cosine Similarity
- Skill Extraction
- Skill Matching
- Resume Summary
- Resume Statistics

### 4. Results

You'll receive:

- ATS Match Score
- Skills Found
- Missing Skills
- Resume-only Skills
- Resume Summary
- Improvement Suggestions
- Interactive Charts

---

## 🧠 Technologies Used

- Python 3
- Streamlit
- Plotly
- pdfplumber
- TF-IDF
- Cosine Similarity
- Pure Python NLP

---

## 📊 ATS Scoring

The ATS score is calculated using:

- TF-IDF Vectorization
- Cosine Similarity

The score ranges from **0–100%**, indicating how closely the resume aligns with the provided job description.

---

## 📦 Installation

### Clone the repository

```bash
git clone https://github.com/yourusername/AI-Resume-Analyzer.git

cd AI-Resume-Analyzer
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Run the application

```bash
streamlit run app.py
```

The application will launch at:

```
http://localhost:8501
```

---

## 📈 Features Included

✅ Resume PDF Extraction

✅ ATS Match Score

✅ Skill Detection

✅ Missing Skill Analysis

✅ Resume Summary

✅ Resume Statistics

✅ Reading Time Estimation

✅ Interactive Gauge Chart

✅ Skills Coverage Chart

✅ Resume Suggestions

---

## 🛠️ Future Improvements

- Resume keyword optimization
- Multiple resume comparison
- AI-generated resume rewriting
- GPT-powered suggestions
- Export analysis to PDF
- Resume ranking against multiple JDs
- OCR support for scanned resumes
- Dark mode

---



