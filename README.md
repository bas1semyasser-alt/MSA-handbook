# Handbook Assistant (MSA Business Major)

A Streamlit chatbot web app that answers student questions **only** from the faculty student handbook PDF and cites the exact page number for every fact.

## Features
- Upload a handbook PDF in the sidebar (or place `handbook.pdf` next to `app.py`).
- Strictly cites PDF page numbers like `(Page 3)`.
- Refuses to invent answers when information is missing and directs students to Student Affairs.
- Bilingual support: replies in English or Arabic (including Egyptian dialect) with right-to-left (RTL) display.
- Short conversation memory (last 4 Q/A pairs).
- Downloadable CSV test log from the sidebar.

## How to Run Locally (Windows)
1. Create a virtual environment and activate it:
   ```cmd
   python -m venv venv
   venv\Scripts\activate
