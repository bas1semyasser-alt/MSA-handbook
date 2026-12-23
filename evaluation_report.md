# Evaluation Report — Handbook Assistant

## 1. Method
- **Handbook used:** Sample 5-page PDF created for Faculty of Management Sciences (Business Major), MSA University *(replace with official handbook once available)*.
- **Test set:** 30 questions in `test_questions.csv` (20 in-handbook facts & multi-page, 5 not-in-handbook traps, 5 Arabic dialect / typo / ambiguous).
- **Script:** `run_tests.py` calling `assistant_core.py` with `temperature=0.1` and `MODEL_NAME="gemini-flash-latest"`.
- **Grading:** Each response is manually reviewed by the student for accuracy (`correct` / `partly correct` / `wrong`), hallucination, and correct page citation (`yes` / `no`).

## 2. Results Summary (Before vs After Prompt Improvements)
| Metric | Before Changes | After Changes |
|---|---|---|
| Total questions tested | [FILL AFTER RUN] | [FILL AFTER RUN] |
| Correct | [FILL AFTER RUN] | [FILL AFTER RUN] |
| Partly correct | [FILL AFTER RUN] | [FILL AFTER RUN] |
| Wrong | [FILL AFTER RUN] | [FILL AFTER RUN] |
| Accuracy (%) | [FILL AFTER RUN] | [FILL AFTER RUN] |
| Invented / hallucinated answers | [FILL AFTER RUN] | [FILL AFTER RUN] |
| Wrong page citations | [FILL AFTER RUN] | [FILL AFTER RUN] |
| Correctly refused "not in handbook" (out of 5) | [FILL AFTER RUN] | [FILL AFTER RUN] |

## 3. Real Failure Examples & Fixes
*(Fill with 3–5 real examples from `results.csv` after running `run_tests.py`.)*
1. **Question:** [COPY FROM results.csv]
   - **What went wrong:** [e.g., missed page citation / answered a trap question]
   - **Fix applied:** [e.g., tightened system instruction rule X]
   - **Result after re-run:** [PASS / FAIL]

## 4. Limitations
- **PDF page index vs printed page number:** Citations refer to the PDF page index (`[Page N]`), which may differ from the printed page number if the PDF has a cover or table of contents.
- **Scanned PDFs:** Image-only PDFs cannot be read by `pypdf` and trigger an error message.
- **Free-tier rate limits:** Rapid questions may hit Gemini API free-tier limits (`429`).
- **Official verification:** Always confirm critical deadlines, failing rules, withdrawal, and fees with the Student Affairs Office.
