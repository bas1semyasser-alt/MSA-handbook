import csv
import os
import time
from assistant_core import (
    MODEL_NAME,
    extract_pdf_text,
    extract_cited_pages,
    ask_handbook,
)

HANDBOOK_PATH = "handbook.pdf"
INPUT_CSV = "test_questions.csv"
OUTPUT_CSV = "results.csv"
DELAY_BETWEEN_CALLS_SEC = 5  # Safe spacing for free-tier limits


def detect_not_found(answer: str) -> str:
    """Flags whether the bot indicated the answer was not found in the handbook."""
    lowered = answer.lower()
    keywords = [
        "could not find",
        "not in the handbook",
        "does not contain",
        "not mentioned",
        "no information",
        "مش موجود",
        "لم أجد",
        "غير موجود",
        "لا يوجد",
    ]
    return "YES" if any(k in lowered for k in keywords) else "NO"


def main():
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        api_key = input("Paste your GEMINI_API_KEY (it will not be saved): ").strip()

    if not os.path.exists(HANDBOOK_PATH):
        print(f"Error: {HANDBOOK_PATH} not found.")
        return

    handbook_text, page_count, has_text = extract_pdf_text(HANDBOOK_PATH)
    if not has_text:
        print("Error: PDF has no extractable text.")
        return

    print(f"Loaded {HANDBOOK_PATH} ({page_count} pages). Model: {MODEL_NAME}")

    rows = []
    with open(INPUT_CSV, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    fieldnames = [
        "id",
        "category",
        "question",
        "expected_answer_draft",
        "expected_page_draft",
        "bot_answer",
        "cited_pages_detected",
        "flagged_not_found",
        "student_verdict",
        "page_correct",
        "notes",
    ]

    with open(OUTPUT_CSV, mode="w", encoding="utf-8-sig", newline="") as out_f:
        writer = csv.DictWriter(out_f, fieldnames=fieldnames)
        writer.writeheader()

        for row in rows:
            qid = row["id"]
            question = row["question"]
            print(f"[{qid}/{len(rows)}] Asking: {question[:60]}...")

            answer = ""
            for attempt in range(3):
                try:
                    answer = ask_handbook(
                        api_key=api_key,
                        handbook_text=handbook_text,
                        question=question,
                        history=None,
                        model_name=MODEL_NAME,
                    )
                    break
                except Exception as e:
                    err = str(e).lower()
                    if "429" in err or "quota" in err or "rate" in err:
                        wait_time = 20 * (attempt + 1)
                        print(f"  Rate limit hit. Waiting {wait_time}s before retry...")
                        time.sleep(wait_time)
                    else:
                        answer = f"ERROR: {e}"
                        break

            cited = extract_cited_pages(answer)
            not_found_flag = (
                detect_not_found(answer) if row["category"] == "not_in_handbook" else ""
            )

            writer.writerow(
                {
                    "id": qid,
                    "category": row["category"],
                    "question": question,
                    "expected_answer_draft": row["expected_answer_draft"],
                    "expected_page_draft": row["expected_page_draft"],
                    "bot_answer": answer,
                    "cited_pages_detected": ", ".join(str(p) for p in cited),
                    "flagged_not_found": not_found_flag,
                    "student_verdict": "",  # Fill manually: correct / partly correct / wrong
                    "page_correct": "",     # Fill manually: yes / no / N/A
                    "notes": "",
                }
            )
            out_f.flush()
            time.sleep(DELAY_BETWEEN_CALLS_SEC)

    print(f"Done! Results saved to {OUTPUT_CSV}. Please review and grade each row.")


if __name__ == "__main__":
    main()
