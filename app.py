
# =========================================
# BRIEFLY AI - MAIN FLASK APPLICATION
# =========================================

from flask import Flask, render_template, request, jsonify, send_file

from summarizer import summarize_text

from pypdf import PdfReader

from docx import Document

from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib import colors

import sqlite3


# Initialize Flask
app = Flask(__name__)

# ==========================================
# BRIEFLY AI - DATABASE INITIALIZATION
# ==========================================

def initialize_database():

    connection = sqlite3.connect("briefly_ai.db")

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS summary_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            original_text TEXT NOT NULL,
            summary TEXT NOT NULL,
            summary_length TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


initialize_database()

# Maximum upload size: 10 MB
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {"pdf", "docx", "txt"}


# =========================================
# HOMEPAGE
# =========================================

@app.route("/")
def home():
    return render_template("index.html")


# =========================================
# CHECK FILE EXTENSION
# =========================================

def allowed_file(filename):

    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower()
        in ALLOWED_EXTENSIONS
    )


# =========================================
# EXTRACT TEXT FROM DOCUMENTS
# =========================================

def extract_text(file_bytes, extension):

    # Read TXT
    if extension == "txt":

        return file_bytes.decode("utf-8-sig")

    # Read PDF
    elif extension == "pdf":

        pdf = PdfReader(BytesIO(file_bytes))

        if pdf.is_encrypted:
            raise ValueError("Password-protected PDFs are not supported.")

        pages = []

        for page in pdf.pages:
            pages.append(page.extract_text() or "")

        return "\n".join(pages)

    # Read DOCX
    elif extension == "docx":

        document = Document(BytesIO(file_bytes))

        content = []

        for paragraph in document.paragraphs:
            if paragraph.text.strip():
                content.append(paragraph.text)

        # Also extract text from tables
        for table in document.tables:

            for row in table.rows:

                row_text = [
                    cell.text.strip()
                    for cell in row.cells
                ]

                content.append(" | ".join(row_text))

        return "\n".join(content)

    return ""


# =========================================
# DOCUMENT UPLOAD API
# =========================================

@app.route("/upload", methods=["POST"])
def upload_file():

    try:

        if "file" not in request.files:

            return jsonify({
                "success": False,
                "error": "No file was uploaded."
            }), 400

        uploaded_file = request.files["file"]

        if not uploaded_file.filename:

            return jsonify({
                "success": False,
                "error": "Please select a file."
            }), 400

        if not allowed_file(uploaded_file.filename):

            return jsonify({
                "success": False,
                "error": "Only PDF, DOCX and TXT files are supported."
            }), 400

        extension = uploaded_file.filename.rsplit(".", 1)[1].lower()

        # Read file into memory
        file_bytes = uploaded_file.read()

        if not file_bytes:

            return jsonify({
                "success": False,
                "error": "The uploaded file is empty."
            }), 400

        # Extract document text
        extracted_text = extract_text(file_bytes, extension)

        if not extracted_text.strip():

            return jsonify({
                "success": False,
                "error": "No readable text found in this document."
            }), 400

        return jsonify({
            "success": True,
            "filename": uploaded_file.filename,
            "text": extracted_text,
            "message": "Document uploaded and text extracted successfully."
        })

    except ValueError as error:

        return jsonify({
            "success": False,
            "error": str(error)
        }), 400

    except Exception:

        app.logger.exception("Document upload failed")

        return jsonify({
            "success": False,
            "error": "Unable to process this document."
        }), 500


# =========================================
# SUMMARIZATION API
# =========================================

@app.route("/summarize", methods=["POST"])
def summarize():

    try:

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "success": False,
                "error": "Invalid request data."
            }), 400

        text = data.get("text", "").strip()

        summary_length = data.get("length", "medium")

        if not text:
            return jsonify({
                "success": False,
                "error": "Please enter some text."
            }), 400

        if summary_length not in ["short", "medium", "detailed"]:
            return jsonify({
                "success": False,
                "error": "Invalid summary length."
            }), 400

        result = summarize_text(text, summary_length)

            # Save summary to database
                    # Save summary to database
        connection = sqlite3.connect("briefly_ai.db")
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO summary_history
            (original_text, summary, summary_length)
            VALUES (?, ?, ?)
        """, (text, result, summary_length))

        connection.commit()
        connection.close()
    
        return jsonify({
            "success": True,
            "summary": result
        })

    except Exception:

        app.logger.exception("Summarization failed")

        return jsonify({
            "success": False,
            "error": "Something went wrong. Please try again."
        }), 500


# =========================================
# FILE SIZE ERROR HANDLER
# =========================================

@app.errorhandler(413)
def file_too_large(error):

    return jsonify({
        "success": False,
        "error": "File too large. Maximum size is 10 MB."
    }), 413

# ==========================================
# BRIEFLY AI - PDF SUMMARY DOWNLOAD
# ==========================================

@app.route("/download-pdf", methods=["POST"])

def download_pdf():

    data = request.get_json()
    summary = data.get("summary", "").strip()

    if not summary:
        return jsonify({
            "success": False,
            "error": "No summary available to download."
        }), 400

    pdf_buffer = BytesIO()

    pdf = SimpleDocTemplate(
        pdf_buffer,
        pagesize=A4,
        rightMargin=50,
        leftMargin=50,
        topMargin=50,
        bottomMargin=50
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        fontSize=20,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#6545B5"),
        spaceAfter=25
    )

    body_style = ParagraphStyle(
        "CustomBody",
        parent=styles["BodyText"],
        fontSize=11,
        leading=18,
        spaceAfter=12
    )

    story = [
        Paragraph("Briefly AI - Summary", title_style),
        Spacer(1, 10)
    ]

    for paragraph in summary.split("\n"):
        if paragraph.strip():
            safe_text = (
                paragraph.replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
            )

            story.append(
                Paragraph(safe_text, body_style)
            )

    pdf.build(story)

    pdf_buffer.seek(0)

    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name="Briefly_AI_Summary.pdf",
        mimetype="application/pdf"
    )

# ==========================================
# BRIEFLY AI - SUMMARY HISTORY API
# ==========================================

@app.route("/history", methods=["GET"])
def get_summary_history():

    connection = sqlite3.connect("briefly_ai.db")
    connection.row_factory = sqlite3.Row

    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, summary, summary_length, created_at
        FROM summary_history
        ORDER BY created_at DESC
    """)

    history = [dict(row) for row in cursor.fetchall()]

    connection.close()

    return jsonify({
        "success": True,
        "history": history
    })

# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":
    app.run(debug=True)