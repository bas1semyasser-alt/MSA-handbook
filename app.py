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

DEFAULT_HANDBOOK_PATH = "handbook.pdf"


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


# --- Sidebar ---
with st.sidebar:
    st.title("Handbook Assistant")
    st.caption("Faculty of Management Sciences (Business) - MSA")

    uploaded_file = st.file_uploader(
        "Upload Student Handbook (PDF)",
        type=["pdf"],
        help="Upload any PDF handbook to ask questions about it.",
    )

    if st.button("Clear chat history"):
        st.session_state.messages = []
        st.session_state.test_log = []
        st.rerun()


# --- Load PDF (Uploaded first, otherwise default handbook.pdf) ---
@st.cache_data(show_spinner=False)
def load_pdf_cached(file_bytes: bytes):
    return extract_pdf_text(file_bytes)


if uploaded_file is not None:
    file_bytes = uploaded_file.getvalue()
    loaded_name = uploaded_file.name
elif os.path.exists(DEFAULT_HANDBOOK_PATH):
    with open(DEFAULT_HANDBOOK_PATH, "rb") as f:
        file_bytes = f.read()
    loaded_name = DEFAULT_HANDBOOK_PATH
else:
    st.title("📘 Handbook Assistant")
    st.info("Please upload a Student Handbook PDF from the left sidebar to get started.")
    st.stop()

handbook_text, page_count, has_text = load_pdf_cached(file_bytes)

if not has_text:
    st.error(
        f"`{loaded_name}` has no extractable text (it looks like scanned images)."
    )
    st.stop()

# Warn if text is very long
if len(handbook_text) > 120_000:
    st.warning(
        f"Warning: `{loaded_name}` is very long ({page_count} pages, "
        f"{len(handbook_text):,} characters). Answers may be slower or hit rate limits."
    )

# --- Main Header ---
st.title("📘 Handbook Assistant")
st.caption(
    f"Loaded: **{loaded_name}** ({page_count} pages) | "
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

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        render_message_text(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Searching handbook..."):
            try:
                answer = ask_handbook(
                    api_key=api_key,
                    handbook_text=handbook_text,
                    question=prompt,
                    history=st.session_state.messages[:-1],
                    model_name=MODEL_NAME,
                )
                render_message_text(answer)
                st.session_state.messages.append({"role": "assistant", "content": answer})
                st.session_state.test_log.append(
                    {"question": prompt, "answer": answer}
                )
            except Exception as e:
                err_msg = str(e).lower()
                if "api key" in err_msg or "unauthorized" in err_msg or "401" in err_msg:
                    st.error("Invalid API key configured on the server.")
                elif "quota" in err_msg or "429" in err_msg or "rate" in err_msg:
                    st.error(f"Rate limit details: {e}")
                elif "not found" in err_msg or "model" in err_msg:
                    st.error(
                        f"Model '{MODEL_NAME}' is currently unavailable. "
                        f"Details: {e}"
                    )
                else:
                    st.error(f"Something went wrong: {e}")

# --- Download Test Log Button (in sidebar) ---
with st.sidebar:
    st.divider()
    if st.session_state.test_log:
        csv_buffer = io.StringIO()
        writer = csv.DictWriter(csv_buffer, fieldnames=["question", "answer"])
        writer.writeheader()
        writer.writerows(st.session_state.test_log)
        st.download_button(
            label="Download test log (CSV)",
            data=csv_buffer.getvalue().encode("utf-8-sig"),
            file_name="handbook_test_log.csv",
            mime="text/csv",
        )
