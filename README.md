# Briefly AI – Intelligent Text Summarizer

**Understand more. Read less.**

Briefly AI is an intelligent text summarization web application developed using Python and Flask. It helps users convert lengthy text and documents into shorter, meaningful summaries.

The project uses an extractive text summarization algorithm to identify important sentences and generate concise summaries.

## Features

- **Text Summarization:** Summarize long text into shorter content.
- **Multiple Summary Lengths:** Choose Short, Medium, or Detailed summaries.
- **Document Upload:** Upload PDF, DOCX, and TXT files.
- **Summary History:** View previously generated summaries.
- **Copy Summary:** Copy generated summaries easily.
- **PDF Export:** Download summaries as PDF files.
- **Dark and Light Mode:** Switch between themes.
- **Responsive Interface:** Clean and user-friendly web design.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| HTML5 | Webpage structure |
| CSS3 | Styling and responsive design |
| JavaScript | Frontend interactions |
| SQLite | Database |
| PyPDF | PDF text extraction |
| python-docx | DOCX text extraction |

## Project Structure

```text
briefly-ai/
│
├── app.py
├── summarizer.py
├── requirements.txt
├── README.md
│
├── templates/
│   └── index.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── script.js
│   └── images/
│
└── uploads/
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Piyush2602-s/briefly-ai.git
```

### 2. Navigate to the project directory

```bash
cd briefly-ai
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

**Windows:**

```bash
.venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python app.py
```

### 7. Open in your browser

```text
http://127.0.0.1:5000
```

## How It Works

1. Enter text or upload a supported document.
2. Select the desired summary length.
3. Click the Generate Summary button.
4. Briefly AI analyses the text and identifies important sentences.
5. View, copy, or download your generated summary.

## Developer

**Developed by Piyush Sharma**

B.Tech – Computer Science and Engineering (AI Specialization)

Parul University

## Project Information

This project was developed as an academic minor project to demonstrate the practical implementation of Python, Flask, frontend web technologies, database integration, and text processing.

---

**Briefly AI – Making information simpler, one summary at a time.**
