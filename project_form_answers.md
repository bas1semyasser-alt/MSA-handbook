# Project Proposal Form Answers

**1. What real problem does it solve, and for whom?**
Undergraduate students in the Faculty of Management Sciences (Business Major) at MSA University often struggle to find accurate academic rules (such as grading scales, credit-hour limits, retake policies, and withdrawal deadlines) inside a long PDF student handbook. Currently, they ask classmates or WhatsApp groups, which frequently leads to outdated or wrong advice. This matters because wrong information can cause missed deadlines, failed courses, or extra tuition fees, while university staff waste time answering the same repetitive questions.

**2. Have you spoken to a real user from that faculty?**
[DECISION REQUIRED — Choose one after speaking to real users:]
- [ ] Not yet, but we know who we will ask (e.g., [INSERT CLASSMATE/STUDENT NAMES OR YEAR])
- [ ] Not yet
*(Note: Do NOT select "Yes" until you actually interview at least one student from the faculty.)*

**3. What will you build?**
- [x] Web app
- [x] Chatbot

**4. Tools and languages you plan to use**
- [x] Python
- [x] Streamlit (web interface)
- [x] Gemini API (`google-genai` Python SDK)
- [x] `pypdf` (PDF text extraction)
- [x] GitHub & Streamlit Community Cloud (version control and deployment)

**5. How will you use AI, and how will you evaluate where it helped and where it failed?**
We use AI in two ways: (1) Gemini powers the chatbot itself to answer student questions strictly from the extracted handbook text with page citations, and (2) AI coding tools help us write, debug, and document the Python application. To evaluate the app, we will build a test set of ~30 questions (facts from the handbook, missing-information traps, and Arabic/dialect or ambiguous queries) and log every answer in a CSV file. We will manually grade each answer for accuracy, hallucination, and correct page citation, then record both the failures and fixes in our written evaluation report.

