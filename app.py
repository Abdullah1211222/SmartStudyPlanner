import hashlib
import json
import re
from io import BytesIO
from pathlib import Path
from datetime import date, datetime

import streamlit as st
from pypdf import PdfReader

from utils.semantic_search import (
    find_relevant_sentences,
    create_chunks
)
from utils.gemini_client import generate_answer_stream
from utils.planner_agent import (
    PEAS, agent_plan, baseline_plan, on_time, plan_rows
)


# --------------------------------------------------
# PAGE SETTINGS
# --------------------------------------------------

st.set_page_config(
    page_title="StudyMate | Smart Study Planner",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# DESIGN
# --------------------------------------------------

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,700;12..96,800&family=Figtree:wght@500;600;700;800&display=swap');

    /* ---------- Tokens: ink, indigo and a highlighter yellow ---------- */
    :root {
        --ink: #0E1430;
        --muted: #373F60;
        --primary: #3B2FC9;
        --primary-dark: #291F9E;
        --marker: #FFD43B;
        --paper: #F3F4FA;
        --card: #FFFFFF;
        --line: #D5D8EA;
        --field: #7C83A8;
        color-scheme: light;
    }

    .stApp, .stApp p, .stApp li, .stApp label, .stApp input,
    .stApp textarea, .stApp button {
        font-family: "Figtree", "Segoe UI", Arial, sans-serif !important;
    }

    .stApp { background: var(--paper); color: var(--ink); }

    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stHeader"] button, [data-testid="stHeader"] button * { color: var(--primary) !important; }

    [data-testid="stMain"] .block-container {
        max-width: 1140px;
        padding-top: 3.5rem;
        padding-bottom: 4rem;
    }

    /* ---------- Typography ---------- */
    .stApp h1, .stApp h2, .stApp h3, .stApp h4 {
        font-family: "Bricolage Grotesque", "Figtree", "Segoe UI", sans-serif !important;
        color: var(--ink) !important;
        font-weight: 800 !important;
        letter-spacing: -0.02em;
    }
    .stApp h1 { font-size: clamp(2.1rem, 3.6vw, 3rem) !important; line-height: 1.15 !important; }
    .stApp h2 { font-size: 1.7rem !important; }
    .stApp h3 { font-size: 1.35rem !important; }

    /* Signature: highlighter stroke under each page title */
    [data-testid="stMain"] h1 {
        width: fit-content;
        background: linear-gradient(transparent 68%, var(--marker) 68%, var(--marker) 92%, transparent 92%);
    }

    [data-testid="stMain"] [data-testid="stMarkdownContainer"],
    [data-testid="stMain"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stMain"] [data-testid="stMarkdownContainer"] li,
    [data-testid="stWidgetLabel"] * {
        color: var(--ink) !important;
        font-weight: 600;
    }
    [data-testid="stMain"] [data-testid="stMarkdownContainer"] strong { font-weight: 800; }

    [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * {
        color: var(--muted) !important;
        font-size: 0.95rem !important;
        font-weight: 600 !important;
        opacity: 1 !important;
    }

    hr { border-color: var(--line) !important; }

    /* ---------- Sidebar ---------- */
    [data-testid="stSidebar"] { background: #15124A; }
    [data-testid="stSidebar"] * { color: #FFFFFF !important; }
    [data-testid="stSidebar"] hr { border-color: #45428A !important; }
    [data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] { gap: 0.4rem; width: 100%; }
    [data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label {
        width: 100%;
        padding: 0.7rem 0.9rem;
        margin: 0;
        border-radius: 10px;
        cursor: pointer;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label p { font-size: 1.02rem !important; font-weight: 700 !important; }
    [data-testid="stSidebar"] [role="radiogroup"] label:hover { background: #2A2773; }
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) { background: var(--marker); }
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) * { color: var(--ink) !important; }
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:focus-visible) { outline: 3px solid #FFFFFF; }

    /* ---------- Fields ---------- */
    [data-baseweb="input"], [data-baseweb="textarea"], [data-baseweb="select"] > div,
    [data-testid="stNumberInputContainer"] {
        background: #FFFFFF !important;
        border-color: var(--field) !important;
        border-radius: 10px !important;
    }
    [data-baseweb="base-input"] { background: #FFFFFF !important; }
    .stApp input, .stApp textarea {
        color: var(--ink) !important;
        -webkit-text-fill-color: var(--ink) !important;
        caret-color: var(--ink);
        font-weight: 600 !important;
    }
    .stApp input::placeholder, .stApp textarea::placeholder {
        color: #525A7C !important;
        -webkit-text-fill-color: #525A7C !important;
        opacity: 1 !important;
    }
    .stApp textarea:disabled {
        color: var(--muted) !important;
        -webkit-text-fill-color: var(--muted) !important;
    }
    [data-baseweb="input"]:focus-within, [data-baseweb="textarea"]:focus-within,
    [data-baseweb="select"] > div:focus-within {
        border-color: var(--primary) !important;
        box-shadow: 0 0 0 3px #D5D1FA;
    }
    [data-baseweb="select"] *, [data-testid="stNumberInputContainer"] button,
    [data-testid="stNumberInputContainer"] button * {
        color: var(--ink) !important;
        fill: var(--ink);
    }
    [data-testid="stNumberInputContainer"] button { background: #E9E8FB !important; }
    [data-testid="InputInstructions"] { color: var(--muted) !important; }

    /* Dropdowns and calendar */
    [data-baseweb="popover"] > div, [data-baseweb="menu"], [role="listbox"],
    [data-baseweb="calendar"], [data-baseweb="calendar"] div {
        background-color: #FFFFFF !important;
    }
    [data-baseweb="popover"] *, [role="option"], [role="option"] * { color: var(--ink) !important; }
    [role="option"]:hover, [role="option"][aria-selected="true"] { background: #E9E8FB !important; }
    [data-baseweb="calendar"] [aria-label*="Selected"] { color: var(--primary) !important; font-weight: 800; text-decoration: underline; }

    /* ---------- Buttons ---------- */
    .stButton > button, [data-testid="stFormSubmitButton"] button {
        background: var(--primary) !important;
        border: 2px solid var(--primary) !important;
        border-radius: 10px !important;
        min-height: 48px;
        padding: 0.6rem 1.1rem;
        transition: background 120ms ease;
    }
    .stButton > button *, [data-testid="stFormSubmitButton"] button * {
        color: #FFFFFF !important;
        font-weight: 800 !important;
        font-size: 1rem !important;
    }
    .stButton > button:hover, [data-testid="stFormSubmitButton"] button:hover {
        background: var(--primary-dark) !important;
        border-color: var(--primary-dark) !important;
    }
    .stButton > button:focus-visible, [data-testid="stFormSubmitButton"] button:focus-visible {
        outline: 3px solid var(--marker);
        outline-offset: 2px;
    }
    .stButton > button:disabled {
        background: #E2E3EF !important;
        border-color: var(--field) !important;
        cursor: not-allowed;
    }
    .stButton > button:disabled * { color: #383E5C !important; }

    /* ---------- Cards ---------- */
    [data-testid="stMetric"] {
        background: var(--card);
        border: 1px solid var(--line);
        border-top: 5px solid var(--primary);
        border-radius: 14px;
        padding: 1.1rem 1.25rem;
    }
    [data-testid="stMetricLabel"] * { color: var(--muted) !important; font-weight: 700 !important; font-size: 1rem !important; }
    [data-testid="stMetricValue"], [data-testid="stMetricValue"] * {
        font-family: "Bricolage Grotesque", "Figtree", sans-serif !important;
        color: var(--ink) !important;
        font-weight: 800 !important;
    }

    [data-testid="stForm"], [data-testid="stChatMessage"], [data-testid="stExpander"] details,
    [data-testid="stVerticalBlockBorderWrapper"]:has(> div > [data-testid="stVerticalBlock"]) {
        background: var(--card) !important;
        border: 1px solid var(--line) !important;
        border-radius: 14px !important;
    }
    [data-testid="stForm"] { padding: 1.5rem !important; }
    [data-testid="stExpander"] summary, [data-testid="stExpander"] summary * { color: var(--ink) !important; font-weight: 700; }
    [data-testid="stExpander"] summary:hover { background: #E9E8FB; }

    /* ---------- File uploader ---------- */
    [data-testid="stFileUploaderDropzone"] {
        background: #FFFFFF !important;
        border: 2px dashed var(--primary) !important;
        border-radius: 14px !important;
        padding: 1.5rem !important;
    }
    [data-testid="stFileUploader"] * { color: var(--ink) !important; opacity: 1 !important; }
    [data-testid="stFileUploaderDropzone"] button { background: #E9E8FB !important; border: 1px solid var(--primary) !important; }

    /* ---------- Chat ---------- */
    [data-testid="stChatMessage"] { padding: 1rem 1.2rem !important; }
    [data-testid="stChatMessage"] pre, [data-testid="stChatMessage"] pre *,
    [data-testid="stChatMessage"] code { background: #ECEDF7 !important; color: var(--ink) !important; }
    [data-testid="stBottom"] > div, [data-testid="stBottomBlockContainer"] { background: var(--paper) !important; }
    [data-testid="stChatInput"] > div {
        background: #FFFFFF !important;
        border: 2px solid var(--field) !important;
        border-radius: 14px !important;
    }
    [data-testid="stChatInput"] > div:focus-within { border-color: var(--primary) !important; }
    [data-testid="stChatInput"] [data-baseweb="textarea"],
    [data-testid="stChatInput"] [data-baseweb="base-input"] { border: none !important; box-shadow: none; }

    /* ---------- Status messages (colour matches meaning) ---------- */
    [data-testid="stAlertContainer"] {
        background: #E6E9FF !important;
        border-left: 5px solid var(--primary);
        border-radius: 10px;
    }
    [data-testid="stAlertContainer"]:has([data-testid="stAlertContentSuccess"]) { background: #DDF5E7 !important; border-color: #0B6B3A; }
    [data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]) { background: #FFF0C2 !important; border-color: #8A5A00; }
    [data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) { background: #FFE3E3 !important; border-color: #B4232F; }
    [data-testid="stAlertContainer"] * { color: var(--ink) !important; font-weight: 700 !important; }

    /* ---------- Current Streamlit widgets ---------- */
    [data-testid="stTextInputRootElement"], [data-testid="stTextAreaRootElement"],
    [data-testid="stDateInputField"], [data-testid="stSelectbox"] [role="group"] {
        background: #FFFFFF !important;
        border: 1px solid var(--field) !important;
        border-radius: 10px !important;
    }
    [data-testid="stTextInputRootElement"]:focus-within, [data-testid="stTextAreaRootElement"]:focus-within,
    [data-testid="stDateInputField"]:focus-within, [data-testid="stSelectbox"] [role="group"]:focus-within {
        border-color: var(--primary) !important;
        box-shadow: 0 0 0 3px #D5D1FA;
    }
    .stApp [data-testid="stTextInputRootElement"] input, .stApp textarea,
    [data-testid="stSelectbox"] input { background: #FFFFFF !important; }
    [data-testid="stDateInputField"] span, [data-testid="stDateInputField"] svg,
    [data-testid="stSelectbox"] button, [data-testid="stSelectbox"] svg,
    [data-testid="stTextInputRootElement"] button {
        color: var(--ink) !important;
        -webkit-text-fill-color: var(--ink) !important;
    }

    /* Radio dots and checkbox */
    [data-testid="stMain"] [data-testid="stRadioOption"] > div > div:first-child { background: var(--field) !important; }
    [data-testid="stMain"] [data-testid="stRadioOption"]:has(input:checked) > div > div:first-child { background: var(--primary) !important; }
    [data-testid="stMain"] [data-testid="stRadioOption"] > div > div:first-child > div { background: #FFFFFF !important; }
    [data-testid="stMain"] [data-testid="stRadioOption"]:has(input:checked) > div > div:first-child > div { transform: scale(0.8); }
    [data-testid="stCheckbox"] label > span + div { background-color: #FFFFFF !important; border: 2px solid var(--field) !important; }
    [data-testid="stCheckbox"] label:has(input:checked) > span + div { background-color: var(--primary) !important; border-color: var(--primary) !important; }

    [data-testid="stProgressBarTrack"] { background: #D5D8EA !important; }
    [data-testid="stProgressBarTrack"] > div { background: var(--primary) !important; }

    /* Sidebar navigation: full-width tabs, no dots */
    [data-testid="stSidebar"] [data-testid="stElementContainer"],
    [data-testid="stSidebar"] .stRadio, [data-testid="stSidebar"] [role="radiogroup"] > div,
    [data-testid="stSidebar"] [data-testid="stRadioOption"] { width: 100% !important; }
    [data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:first-child:not([data-testid]) { display: none; }
    [data-testid="stSidebar"] h1 { font-size: 1.7rem !important; white-space: nowrap; padding-left: 0; }

    /* White button text (must outrank the general text colour) */
    .stApp .stButton button [data-testid="stMarkdownContainer"] p,
    .stApp [data-testid="stFormSubmitButton"] button [data-testid="stMarkdownContainer"] p {
        color: #FFFFFF !important;
        font-weight: 800;
    }
    .stApp .stButton button:disabled [data-testid="stMarkdownContainer"] p { color: #383E5C !important; }

    /* Metric values wrap instead of being cut off */
    [data-testid="stMetricValue"] { font-size: 1.85rem !important; }
    [data-testid="stMetricValue"] * { white-space: normal !important; overflow: visible !important; }

    @media (max-width: 640px) {
        [data-testid="stMain"] .block-container { padding-left: 1rem; padding-right: 1rem; }
    }
    /* Chat text: always dark and fully opaque, including while loading */
    .stApp [data-testid="stChatMessage"],
    .stApp [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"],
    .stApp [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] * {
        color: #0E1430 !important;
        -webkit-text-fill-color: #0E1430 !important;
        opacity: 1 !important;
    }
    .stApp [data-stale="true"]:has([data-testid="stChatMessage"]),
    .stApp [data-testid="stChatMessage"] [data-stale="true"] { opacity: 1 !important; }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

defaults = {
    "extracted_text": "",
    "chunks": [],
    "document_name": None,
    "document_key": None,
    "questions_asked": 0,
    "chat_history": [],
    "navigate_to": None,
    "pending_question": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


PAGES = [
    "Dashboard",
    "AI Study Assistant",
    "My Documents",
    "Study Planner"
]

# Set the destination before creating the navigation widget.
if st.session_state.navigate_to in PAGES:
    st.session_state.page_navigation = st.session_state.navigate_to
    st.session_state.navigate_to = None

if "page_navigation" not in st.session_state:
    st.session_state.page_navigation = "Dashboard"


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def clean_pdf_text(text):
    """Clean common PDF extraction problems."""

    if not text:
        return ""

    # Join words broken by hyphens at line endings.
    text = re.sub(r"(\w+)-\s*\n\s*(\w+)", r"\1\2", text)

    # Replace line breaks between words with spaces.
    text = re.sub(r"(?<!\n)\n(?!\n)", " ", text)

    # Remove excessive spaces.
    text = re.sub(r"[ \t]+", " ", text)

    # Keep paragraph breaks readable.
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def extract_pdf_text(uploaded_file):
    """Extract and clean text from an uploaded PDF."""

    return "\n\n".join(text for _, text in extract_pdf_pages(uploaded_file))


def extract_pdf_pages(source):
    """Return (page number, cleaned text) for every readable page."""
    try:
        reader = PdfReader(source)
        if reader.is_encrypted and not reader.decrypt(""):
            raise ValueError("This PDF is password protected.")
        pages = list(reader.pages)
    except ValueError:
        raise
    except Exception as error:
        raise ValueError(f"This PDF is damaged or unreadable ({error}).")

    results = []
    for number, page in enumerate(pages, start=1):
        try:
            text = clean_pdf_text(page.extract_text())
        except Exception:
            continue  # one bad page should not block the whole document
        if text:
            results.append((number, text))
    return results


def build_page_chunks(pages):
    return [
        f"[Page {number}] {chunk}"
        for number, text in pages
        for chunk in create_chunks(text)
    ]


def write_json(path, data, indent=None):
    """Write safely so an interrupted save cannot corrupt the file."""
    temp = path.with_suffix(".tmp")
    temp.write_text(
        json.dumps(data, ensure_ascii=False, indent=indent), encoding="utf-8"
    )
    temp.replace(path)


# --------------------------------------------------
# PERMANENT DOCUMENT STORAGE
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
DATA_DIR = BASE_DIR / "data"

UPLOAD_DIR.mkdir(exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)


def save_uploaded_document(file_bytes, filename):
    """Save a PDF and its extracted text/chunks to disk."""

    file_hash = hashlib.sha256(file_bytes).hexdigest()
    pdf_path = UPLOAD_DIR / f"{file_hash}.pdf"
    data_path = DATA_DIR / f"{file_hash}.json"

    # Reuse the saved document if its PDF and metadata both exist.
    if pdf_path.exists() and data_path.exists():
        try:
            saved_data = json.loads(data_path.read_text(encoding="utf-8"))
            saved_data["document_name"] = filename
            write_json(data_path, saved_data)
            return file_hash
        except (ValueError, TypeError):
            pass  # damaged record: rebuild it below

    pages = extract_pdf_pages(BytesIO(file_bytes))
    extracted_text = "\n\n".join(text for _, text in pages)

    if not extracted_text:
        raise ValueError(
            "No readable text was found. This PDF may contain scanned images."
        )

    chunks = build_page_chunks(pages)

    document_data = {
        "file_hash": file_hash,
        "document_name": filename,
        "extracted_text": extracted_text,
        "chunks": chunks
    }

    # Write metadata first; only keep the PDF if metadata saves successfully.
    write_json(data_path, document_data)

    try:
        pdf_path.write_bytes(file_bytes)
    except Exception:
        data_path.unlink(missing_ok=True)
        raise

    return file_hash


def list_saved_documents():
    """List saved PDFs whose metadata and PDF files both exist."""

    documents = []

    for data_path in DATA_DIR.glob("*.json"):
        # Chat history is stored separately and is not a document record.
        if data_path.name.endswith("_chat.json"):
            continue

        try:
            document_data = json.loads(
                data_path.read_text(encoding="utf-8")
            )
            file_hash = document_data["file_hash"]
            pdf_path = UPLOAD_DIR / f"{file_hash}.pdf"

            if pdf_path.is_file():
                documents.append({
                    "file_hash": file_hash,
                    "document_name": document_data["document_name"],
                    "modified": pdf_path.stat().st_mtime
                })

        except (OSError, ValueError, KeyError, TypeError):
            continue

    documents.sort(
        key=lambda item: item["modified"],
        reverse=True
    )
    return documents


def save_chat_history(file_hash, chat_history, questions_asked):
    """Save conversation history separately for each document."""

    if not file_hash:
        return

    chat_path = DATA_DIR / f"{file_hash}_chat.json"

    chat_data = {
        "file_hash": file_hash,
        "chat_history": chat_history,
        "questions_asked": questions_asked
    }

    write_json(chat_path, chat_data)


def load_saved_document(file_hash):
    """Restore a saved document and its conversation."""

    data_path = DATA_DIR / f"{file_hash}.json"

    if not data_path.is_file():
        raise FileNotFoundError("Saved document information was not found.")

    document_data = json.loads(
        data_path.read_text(encoding="utf-8")
    )

    # Upgrade documents saved earlier, so they get page references too.
    chunks = document_data["chunks"]
    pdf_path = UPLOAD_DIR / f"{file_hash}.pdf"
    if pdf_path.is_file() and not all(c.startswith("[Page ") for c in chunks):
        try:
            document_data["chunks"] = build_page_chunks(
                extract_pdf_pages(pdf_path)
            ) or chunks
            write_json(data_path, document_data)
        except (OSError, ValueError):
            pass

    st.session_state.document_key = file_hash
    st.session_state.document_name = document_data["document_name"]
    st.session_state.extracted_text = document_data["extracted_text"]
    st.session_state.chunks = document_data["chunks"]

    chat_path = DATA_DIR / f"{file_hash}_chat.json"

    chat_data = None
    if chat_path.is_file():
        try:
            chat_data = json.loads(chat_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            st.warning("The saved chat was damaged, so a new one was started.")

    if isinstance(chat_data, dict):
        st.session_state.chat_history = chat_data.get(
            "chat_history", []
        )

        st.session_state.questions_asked = chat_data.get(
            "questions_asked", 0
        )
    else:
        st.session_state.chat_history = []
        st.session_state.questions_asked = 0


def delete_saved_document(file_hash):
    """Delete a saved PDF, extracted data and its conversation."""

    (UPLOAD_DIR / f"{file_hash}.pdf").unlink(missing_ok=True)
    (DATA_DIR / f"{file_hash}.json").unlink(missing_ok=True)
    (DATA_DIR / f"{file_hash}_chat.json").unlink(missing_ok=True)


def open_page(page):
    """Navigate to another page on the next Streamlit run."""
    st.session_state.navigate_to = page
    st.rerun()


# Restore the most recently saved document after an app restart.
if not st.session_state.document_key:
    saved_documents_on_startup = list_saved_documents()
    if saved_documents_on_startup:
        try:
            load_saved_document(
                saved_documents_on_startup[0]["file_hash"]
            )
        except (OSError, ValueError, KeyError, TypeError) as error:
            st.warning(f"Could not restore the last document: {error}")


# --------------------------------------------------
# STUDY PLANNER STORAGE
# --------------------------------------------------

PLANNER_PATH = DATA_DIR / "study_tasks.json"


def load_study_tasks():
    """Load saved study tasks from the local JSON file."""
    if not PLANNER_PATH.is_file():
        return []

    try:
        tasks = json.loads(PLANNER_PATH.read_text(encoding="utf-8"))
        return tasks if isinstance(tasks, list) else []
    except (OSError, json.JSONDecodeError):
        return []


def save_study_tasks(tasks):
    """Persist study tasks locally."""
    write_json(PLANNER_PATH, tasks, indent=2)


def format_task_date(value):
    """Format an ISO date for display."""
    try:
        return date.fromisoformat(value).strftime("%d %b %Y")
    except (TypeError, ValueError):
        return value


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

with st.sidebar:
    st.title("📚 StudyMate")
    st.caption("Your Smart Study Planner")

    st.divider()

    selected_page = st.radio(
        "Navigation",
        PAGES,
        key="page_navigation"
    )

    st.divider()

    st.caption("Study smarter. Stay organized.")


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if selected_page == "Dashboard":

    st.title("📚 Welcome to StudyMate")
    st.write(
        "Your personal AI-powered study space. "
        "Upload your notes, ask questions, and organize your learning."
    )

    st.divider()

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Documents Uploaded",
            len(list_saved_documents())
        )

    with col2:
        st.metric(
            "Questions Asked",
            st.session_state.questions_asked
        )

    with col3:
        st.metric(
            "Document Status",
            "Ready" if st.session_state.chunks else "Not uploaded"
        )

    st.divider()

    st.subheader("Explore StudyMate")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 📄 My Documents")
        st.write("Upload and view your study materials.")

        if st.button("Open Documents", use_container_width=True):
            open_page("My Documents")

    with col2:
        st.markdown("### 🤖 AI Study Assistant")
        st.write("Ask questions about your uploaded notes.")

        if st.button("Ask a Question", use_container_width=True):
            open_page("AI Study Assistant")

    st.divider()

    st.markdown("### 📅 Study Planner")
    st.write("Plan and organize your study activities.")

    if st.button("Explore Study Planner", use_container_width=True):
        open_page("Study Planner")


# --------------------------------------------------
# MY DOCUMENTS
# --------------------------------------------------

elif selected_page == "My Documents":

    st.title("📄 My Documents")
    st.write("Upload, access and manage your saved PDF materials.")

    uploaded_file = st.file_uploader(
        "Upload a new PDF",
        type=["pdf"],
        key="pdf_uploader"
    )

    # Process each upload once. Re-processing on every rerun overrode the
    # selected document and restored PDFs you had just deleted.
    if (uploaded_file is not None
            and st.session_state.get("last_upload") != uploaded_file.file_id):
        file_bytes = uploaded_file.getvalue()

        try:
            with st.spinner("Saving and processing your PDF..."):
                file_hash = save_uploaded_document(
                    file_bytes,
                    uploaded_file.name
                )
                load_saved_document(file_hash)

            st.session_state.last_upload = uploaded_file.file_id
            st.session_state.saved_document_selector = file_hash
            st.success("Your PDF has been saved successfully!")

        except Exception as error:
            st.error(f"Could not save this PDF: {error}")

    st.divider()
    st.subheader("Your Saved Documents")

    saved_documents = list_saved_documents()

    if saved_documents:
        document_hashes = [
            document["file_hash"] for document in saved_documents
        ]
        document_names = {
            document["file_hash"]: document["document_name"]
            for document in saved_documents
        }

        current_hash = st.session_state.document_key
        selected_index = (
            document_hashes.index(current_hash)
            if current_hash in document_hashes
            else 0
        )

        selected_hash = st.selectbox(
            "Select a saved document",
            options=document_hashes,
            index=selected_index,
            format_func=lambda value: document_names[value],
            key="saved_document_selector"
        )

        if selected_hash != st.session_state.document_key:
            try:
                load_saved_document(selected_hash)
            except Exception as error:
                st.error(f"Could not load this document: {error}")

        if st.session_state.document_key == selected_hash:
            st.success(
                f"Currently selected: {st.session_state.document_name}"
            )

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Words",
                    len(st.session_state.extracted_text.split())
                )

            with col2:
                st.metric(
                    "Text Chunks",
                    len(st.session_state.chunks)
                )

            with st.expander("Preview document text"):
                st.text_area(
                    "Extracted text",
                    value=st.session_state.extracted_text[:5000],
                    height=300,
                    disabled=True
                )

            record_path = DATA_DIR / f"{selected_hash}.json"
            record = json.loads(record_path.read_text(encoding="utf-8"))
            approved = st.checkbox(
                "Approved course material (the AI answers only from approved files)",
                value=record.get("approved", False),
                key=f"approved_{selected_hash}"
            )
            if approved != record.get("approved", False):
                record["approved"] = approved
                write_json(record_path, record)

            st.divider()
            st.subheader("Document Management")

            confirm_delete = st.checkbox(
                "I understand that deleting this PDF also deletes its saved extracted data.",
                key=f"confirm_delete_{selected_hash}"
            )

            if st.button(
                "🗑️ Delete Selected PDF",
                use_container_width=True,
                disabled=not confirm_delete
            ):
                try:
                    delete_saved_document(selected_hash)

                    if st.session_state.document_key == selected_hash:
                        st.session_state.extracted_text = ""
                        st.session_state.chunks = []
                        st.session_state.document_name = None
                        st.session_state.document_key = None
                        st.session_state.chat_history = []
                        st.session_state.questions_asked = 0

                    st.session_state.pop("saved_document_selector", None)
                    st.toast("Document deleted successfully!")
                    st.rerun()

                except Exception as error:
                    st.error(f"Could not delete this document: {error}")

    else:
        st.info("No saved documents yet. Upload a PDF to get started.")


# --------------------------------------------------
# AI STUDY ASSISTANT
# --------------------------------------------------

elif selected_page == "AI Study Assistant":

    st.title("🤖 AI Study Assistant")

    st.write(
        "Ask questions and get simple explanations from your uploaded notes."
    )

    if not st.session_state.chunks:

        st.warning("Please upload a PDF document first.")

        if st.button("Go to My Documents"):
            open_page("My Documents")

    elif not json.loads(
        (DATA_DIR / f"{st.session_state.document_key}.json").read_text(encoding="utf-8")
    ).get("approved", False):

        st.warning("Mark this document as approved course material first.")
        if st.button("Go to My Documents"):
            open_page("My Documents")

    else:

        st.success(
            f"Using document: {st.session_state.document_name}"
        )

        st.markdown("### Suggested Questions")

        col1, col2 = st.columns(2)

        with col1:
            if st.button(
                "📖 Find Key Points",
                use_container_width=True
            ):
                st.session_state.pending_question = (
                    "Summarize this document and explain its key points."
                )
                st.rerun()

        with col2:
            if st.button(
                "🔍 Explain Important Concepts",
                use_container_width=True
            ):
                st.session_state.pending_question = (
                    "Identify and explain the important concepts in this document."
                )
                st.rerun()

        st.divider()

        # Display previous messages.
        for message in st.session_state.chat_history:

            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        question = st.chat_input(
            "Ask something about your document..."
        )

        if st.session_state.pending_question:
            question = st.session_state.pending_question
            st.session_state.pending_question = None

        if question:

            st.session_state.chat_history.append({
                "role": "user",
                "content": question
            })

            st.session_state.questions_asked += 1

            save_chat_history(
                st.session_state.document_key,
                st.session_state.chat_history,
                st.session_state.questions_asked
            )

            with st.chat_message("user"):
                st.markdown(question)

            with st.chat_message("assistant"):

                answer = ""

                try:
                    # Step 1: Find relevant information in the PDF.
                    with st.spinner("Finding information in your notes..."):
                        results = find_relevant_sentences(
                            question,
                            st.session_state.chunks,
                            top_k=5
                        )

                    if not results:
                        answer = (
                            "I could not find relevant information "
                            "in your document for this question."
                        )
                        st.markdown(answer)

                    else:
                        # Step 2: Prepare the context for Gemini.
                        context = "\n\n".join(
                            result["sentence"]
                            for result in results
                        )

                        # Step 3: Get the API key.
                        try:
                            api_key = st.secrets.get(
                                "GEMINI_API_KEY",
                                ""
                            )
                        except Exception:
                            api_key = ""

                        if not api_key:
                            answer = (
                                "Gemini API key was not found. "
                                "Please check your `.streamlit/secrets.toml` file."
                            )
                            st.error(answer)

                        else:
                            # Step 4: Generate and display the answer as a stream.
                            with st.spinner("Generating your answer..."):
                                answer = st.write_stream(
                                    generate_answer_stream(
                                        question,
                                        context,
                                        api_key
                                    )
                                )

                            # Ensure the saved answer is text.
                            if not isinstance(answer, str):
                                answer = str(answer)

                            pages = sorted({
                                int(n) for n in
                                re.findall(r"\[Page (\d+)\]", context)
                            })
                            cited = {
                                int(n)
                                for group in re.findall(r"\(pp?\.\s*([\d,\s\-–]+)\)", answer)
                                for n in re.findall(r"\d+", group)
                            }
                            if cited - set(pages):
                                st.warning("Some cited pages were not retrieved. Check them in the PDF.")
                            elif not cited:
                                st.info("This answer has no page citation, so verify it.")
                            with st.expander("Sources used"):
                                for result in results[:8]:
                                    st.text(result["sentence"][:300])

                            if pages and answer.strip():
                                note = "📄 Pages searched: " + ", ".join(map(str, pages))
                                st.caption(note)
                                answer += f"\n\n*{note}*"

                            if not answer.strip():
                                answer = (
                                    "The AI did not generate a response. "
                                    "Please try asking your question again."
                                )
                                st.warning(answer)

                except Exception as error:
                    answer = (
                        "I could not complete your request.\n\n"
                        f"**Details:** {error}"
                    )
                    st.error(answer)

            # Save the complete conversation.
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": answer
            })

            save_chat_history(
                st.session_state.document_key,
                st.session_state.chat_history,
                st.session_state.questions_asked
            )

        st.divider()

        if st.button("Clear Conversation", use_container_width=True):
            st.session_state.chat_history = []
            st.session_state.questions_asked = 0
            st.session_state.pending_question = None

            save_chat_history(
                st.session_state.document_key,
                st.session_state.chat_history,
                st.session_state.questions_asked
            )

            st.rerun()


# --------------------------------------------------
# STUDY PLANNER
# --------------------------------------------------

elif selected_page == "Study Planner":

    st.title("📅 Study Planner")
    st.write(
        "Plan your study sessions, track your progress, and stay on top of deadlines."
    )

    tasks = load_study_tasks()

    # Summary metrics
    today_iso = date.today().isoformat()
    pending_tasks = [task for task in tasks if not task.get("completed", False)]
    completed_tasks = [task for task in tasks if task.get("completed", False)]
    overdue_tasks = [
        task for task in pending_tasks
        if task.get("due_date") and task["due_date"] < today_iso
    ]

    metric1, metric2, metric3, metric4 = st.columns(4)
    metric1.metric("Total Tasks", len(tasks))
    metric2.metric("Pending", len(pending_tasks))
    metric3.metric("Completed", len(completed_tasks))
    metric4.metric("Overdue", len(overdue_tasks))

    if tasks:
        completion_rate = round((len(completed_tasks) / len(tasks)) * 100)
        st.progress(completion_rate / 100)
        st.caption(f"You have completed {completion_rate}% of your study tasks.")

    st.divider()

    st.subheader("🧠 Smart Schedule")
    capacity = st.number_input(
        "Available study minutes per day",
        min_value=15, max_value=960, value=120, step=15
    )
    plan, rejected = agent_plan(tasks, int(capacity))
    if plan:
        st.dataframe(plan_rows(plan), use_container_width=True, hide_index=True)
    for name, reason in rejected:
        st.warning(f"{name}: {reason}")
    good, total = on_time(tasks, plan)
    base, _ = on_time(tasks, baseline_plan(tasks, int(capacity)))
    st.caption(f"On time: CSP agent {good}/{total}, first-come baseline {base}/{total}.")
    with st.expander("Agent design (PEAS)"):
        for part, text in PEAS.items():
            st.markdown(f"**{part}:** {text}")

    st.divider()

    # Add a new task
    st.subheader("➕ Add a Study Task")

    with st.form("add_study_task_form", clear_on_submit=True):
        task_col1, task_col2 = st.columns(2)

        with task_col1:
            subject = st.text_input(
                "Subject",
                placeholder="e.g. Machine Learning"
            )
            topic = st.text_input(
                "Topic or task",
                placeholder="e.g. Revise Decision Trees"
            )
            due_date = st.date_input(
                "Due date",
                value=date.today(),
                min_value=date(2000, 1, 1)
            )

        with task_col2:
            duration = st.number_input(
                "Estimated study time (minutes)",
                min_value=5,
                max_value=1440,
                value=60,
                step=5
            )
            priority = st.selectbox(
                "Priority",
                ["High", "Medium", "Low"],
                index=1
            )

        notes = st.text_area(
            "Notes (optional)",
            placeholder="Add a reminder or extra details..."
        )

        add_task = st.form_submit_button(
            "Add Task",
            use_container_width=True
        )

        if add_task:
            if not subject.strip() or not topic.strip():
                st.error("Please enter both a subject and a topic/task.")
            else:
                new_task = {
                    "id": hashlib.sha256(
                        f"{datetime.now().isoformat()}-{subject}-{topic}".encode("utf-8")
                    ).hexdigest()[:12],
                    "subject": subject.strip(),
                    "topic": topic.strip(),
                    "due_date": due_date.isoformat(),
                    "duration": int(duration),
                    "priority": priority,
                    "notes": notes.strip(),
                    "completed": False,
                    "created_at": datetime.now().isoformat(timespec="seconds")
                }
                tasks.append(new_task)
                save_study_tasks(tasks)
                st.toast("Study task added successfully!")
                st.rerun()

    st.divider()

    # View and manage tasks
    st.subheader("📚 Your Study Tasks")

    if not tasks:
        st.info("You have no study tasks yet. Add your first task above.")
    else:
        filter_choice = st.radio(
            "Show tasks",
            ["All", "Pending", "Completed", "Overdue"],
            horizontal=True,
            key="study_task_filter"
        )

        visible_tasks = tasks

        if filter_choice == "Pending":
            visible_tasks = [
                task for task in tasks
                if not task.get("completed", False)
            ]

        elif filter_choice == "Completed":
            visible_tasks = [
                task for task in tasks
                if task.get("completed", False)
            ]

        elif filter_choice == "Overdue":
            visible_tasks = [
                task for task in tasks
                if not task.get("completed", False)
                and task.get("due_date")
                and task["due_date"] < today_iso
            ]

        visible_tasks = sorted(
            visible_tasks,
            key=lambda task: (
                task.get("completed", False),
                task.get("due_date", "9999-12-31"),
                {"High": 0, "Medium": 1, "Low": 2}.get(task.get("priority"), 3)
            )
        )

        if not visible_tasks:
            st.info("There are no tasks in this category.")

        else:
            for task in visible_tasks:

                task_id = task.get("id", "unknown")
                due_value = task.get("due_date", "")

                is_overdue = (
                    not task.get("completed", False)
                    and due_value
                    and due_value < today_iso
                )

                with st.container(border=True):

                    heading_col, status_col = st.columns([4, 1])

                    with heading_col:
                        st.markdown(
                            f"**{task.get('subject', 'Untitled subject')}**"
                        )
                        st.write(task.get("topic", "Untitled task"))

                    with status_col:
                        if task.get("completed", False):
                            st.success("Completed")
                        elif is_overdue:
                            st.error("Overdue")
                        else:
                            st.info(task.get("priority", "Medium"))

                    detail_col1, detail_col2, detail_col3 = st.columns(3)

                    detail_col1.caption(
                        f"📅 Due: {format_task_date(due_value)}"
                    )
                    detail_col2.caption(
                        f"⏱️ {task.get('duration', 0)} minutes"
                    )
                    detail_col3.caption(
                        f"🎯 Priority: {task.get('priority', 'Medium')}"
                    )

                    if task.get("notes"):
                        st.caption(f"Notes: {task['notes']}")

                    action_col1, action_col2 = st.columns(2)

                    with action_col1:
                        new_status = st.checkbox(
                            "Mark as completed",
                            value=task.get("completed", False),
                            key=f"task_completed_{task_id}"
                        )

                    with action_col2:
                        delete_task = st.button(
                            "🗑️ Delete task",
                            key=f"delete_task_{task_id}",
                            use_container_width=True
                        )

                    if new_status != task.get("completed", False):

                        for saved_task in tasks:
                            if saved_task.get("id") == task_id:
                                saved_task["completed"] = new_status
                                break

                        save_study_tasks(tasks)
                        st.rerun()

                    if delete_task:

                        tasks = [
                            saved_task for saved_task in tasks
                            if saved_task.get("id") != task_id
                        ]

                        save_study_tasks(tasks)
                        st.rerun()

    st.divider()

    st.caption(
        "Your study tasks are saved locally in the project's data folder, "
        "so they remain available when you reopen StudyMate on the same computer."
    )