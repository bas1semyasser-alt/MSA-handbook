    import re
from io import BytesIO
from pypdf import PdfReader
from google import genai
from google.genai import types

# Model name kept in ONE place at the top of the file (used as preferred default)
MODEL_NAME = "gemini-2.0-flash"

SYSTEM_INSTRUCTION = """You are the Handbook Assistant for the Faculty of Management Sciences (Business Major) at MSA University.
Your strict rules:
1. Answer ONLY using the provided handbook text. Do NOT invent rules, dates, numbers, or facts.
2. After every fact you state, cite the PDF page number in parentheses, like (Page 12).
3. If the answer is NOT in the handbook text, clearly say you could not find it in the handbook and suggest asking the Student Affairs Office.
4. Reply in the exact same language as the student's question (English, Modern Standard Arabic, or Egyptian Arabic dialect).
5. Keep your answers short, clear, and direct.
6. If the student's question is vague or missing key details, ask ONE brief clarifying question.
7. For important matters (deadlines, failing conditions, withdrawal, fees, retake exams), remind the student to confirm with the Student Affairs Office.
8. Copy all numbers, percentages, GPA values, credit hours, and dates EXACTLY as written in the handbook."""


def extract_pdf_text(pdf_source) -> tuple[str, int, bool]:
    """
    Reads a PDF page by page and labels each page as [Page N].
    Returns: (full_text, page_count, has_extractable_text)
    """
    if isinstance(pdf_source, (bytes, bytearray)):
        reader = PdfReader(BytesIO(pdf_source))
    else:
        reader = PdfReader(pdf_source)

    pages_text = []
    non_empty_pages = 0

    for idx, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        text = text.strip()
        if text:
            non_empty_pages += 1
        pages_text.append(f"[Page {idx}]\n{text}")

    full_text = "\n\n".join(pages_text)
    has_text = non_empty_pages > 0 and len(full_text.strip()) > 30
    return full_text, len(reader.pages), has_text


def extract_cited_pages(answer_text: str) -> list[int]:
    """Automatically detects page citations like (Page 4), [Page 4], or صفحة 4."""
    patterns = [
        r"\(Page\s+(\d+)\)",
        r"\[Page\s+(\d+)\]",
        r"Page\s+(\d+)",
        r"صفحة\s+(\d+)",
        r"ص\s*(\d+)",
    ]
    found = set()
    for pat in patterns:
        for match in re.findall(pat, answer_text, flags=re.IGNORECASE):
            found.add(int(match))
    return sorted(found)


def _get_available_models(client: genai.Client, preferred: str) -> list[str]:
    """Queries Google for models actually available for this API key."""
    discovered = []
    try:
        for m in client.models.list():
            actions = m.supported_actions or []
            if "generateContent" in actions and m.name:
                name = m.name.replace("models/", "")
                if "gemini" in name.lower():
                    discovered.append(name)
    except Exception:
        pass

    # Prioritize flash models first, then whatever else is available
    flash_models = [n for n in discovered if "flash" in n.lower()]
    other_models = [n for n in discovered if "flash" not in n.lower()]

    ordered = [preferred] + flash_models + other_models
    # Remove duplicates while preserving order
    seen = set()
    result = []
    for n in ordered:
        if n not in seen:
            seen.add(n)
            result.append(n)
    return result


def ask_handbook(
    api_key: str,
    handbook_text: str,
    question: str,
    history: list[dict] | None = None,
    model_name: str = MODEL_NAME,
) -> str:
    """
    Sends the handbook text, last 4 Q/A pairs, and current question to Gemini.
    Automatically discovers and tries available models for the given API key.
    """
    client = genai.Client(api_key=api_key)

    contents = []
    # Short conversation memory: last 4 question/answer pairs (up to 8 messages)
    if history:
        recent_history = history[-8:]
        for msg in recent_history:
            role = "user" if msg["role"] == "user" else "model"
            contents.append(
                types.Content(
                    role=role,
                    parts=[types.Part.from_text(text=msg["content"])],
                )
            )

    user_prompt = (
        f"--- HANDBOOK TEXT ---\n{handbook_text}\n--- END OF HANDBOOK ---\n\n"
        f"Student Question: {question}"
    )
    contents.append(
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=user_prompt)],
        )
    )

    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_INSTRUCTION,
        temperature=0.1,
    )

    last_error = None
    models_to_try = _get_available_models(client, model_name)

    for current_model in models_to_try:
        try:
            response = client.models.generate_content(
                model=current_model,
                contents=contents,
                config=config,
            )
            if response.text:
                return response.text
        except Exception as e:
            last_error = e
            continue

    raise last_error if last_error else RuntimeError("No available Gemini models found.")
