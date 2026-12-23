import csv
import io
import os
import re
import streamlit as st
from assistant_core import MODEL_NAME, extract_pdf_text, ask_handbook

# --- Page Config ---
st.set_page_config(
    page_title="MSA Business Handbook Assistant",
    page_icon="📘",
    layout="centered",
)

HANDBOOK_PATH = "handbook.pdf"


# Helper to detect Arabic text for RTL display
def is_arabic(text: str) -> bool:
    return bool(re.search(r"[\u0600-\u06FF]", text))


def render_message_text(text: str):
    if is_arabic(text):
        st.markdown(
            f'<div dir="rtl" style="text-align: right; line-height: 1.7;">{text}</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(text)


# --- API Key Resolution (secrets -> env var only) ---
def get_api_key() -> str:
    try:
        if "GEMINI_API_KEY" in st.secrets and st.secrets["GEMINI_API_KEY"]:
            return st.secrets["GEMINI_API_KEY"]
    except Exception:
        pass
    return os.getenv("GEMINI_API_KEY", "").strip()


api_key = get_api_key()


# --- Minimal Sidebar ---
with st.sidebar:
    st.title("Handbook Assistant")
    st.caption("Faculty of Management Sciences (Business) - MSA")

    if st.button("Clear chat history"):
        st.session_state.messages = []
        st.session_state.test_log = []
        st.rerun()


# --- Load Handbook PDF Automatically ---
@st.cache_data(show_spinner=False)
def load_pdf_cached(file_bytes: bytes):
    return extract_pdf_text(file_bytes)


if not os.path.exists(HANDBOOK_PATH):
    st.error(
        f"File `{HANDBOOK_PATH}` was not found next to `app.py`. "
        "Please make sure it is named `handbook.pdf` and uploaded in the same folder."
    )
    st.stop()

with open(HANDBOOK_PATH, "rb") as f:
    file_bytes = f.read()

handbook_text, page_count, has_text = load_pdf_cached(file_bytes)

if not has_text:
    st.error(
        f"`{HANDBOOK_PATH}` has no extractable text (it looks like scanned images)."
    )
    st.stop()

# Warn if text is very long
if len(handbook_text) > 120_000:
    st.warning(
        f"Warning: `{HANDBOOK_PATH}` is very long ({page_count} pages, "
        f"{len(handbook_text):,} characters). Answers may be slower or hit rate limits."
    )

# --- Main Header ---
st.title("📘 Handbook Assistant")
st.caption(
    f"Loaded: **{HANDBOOK_PATH}** ({page_count} pages) | "
    "Note: Cited page numbers refer to the PDF page index, not printed numbers."
)

# --- Session State ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "test_log" not in st.session_state:
    st.session_state.test_log = []

# --- Display Chat History ---
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        render_message_text(msg["content"])

# --- Chat Input ---
if prompt := st.chat_input("Ask a question about the handbook (English or Arabic)..."):
    if not api_key:
        st.error(
            "API key is not configured yet. Please add `GEMINI_API_KEY` in "
            "Streamlit Cloud Secrets (or `.streamlit/secrets.toml` locally)."
        )
        st.stop()

    st.session_state.messages.append({"role": "user", "
