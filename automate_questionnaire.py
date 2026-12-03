import csv
import re
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None


def tokenize(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9\-]+", text.lower()))


def load_knowledge_base(kb_path: Path) -> list[dict]:
    if yaml is None:
        raise RuntimeError("PyYAML is required. Run: pip install -r requirements.txt")
    data = yaml.safe_load(kb_path.read_text(encoding="utf-8"))
    return data.get("entries", [])


def match_question(question: str, kb_entries: list[dict]) -> dict:
    q_tokens = tokenize(question)
    best_entry = None
    best_score = 0.0

    for entry in kb_entries:
        kw_set = {k.lower() for k in entry.get("keywords", [])}
        # Match both single tokens and multi-word phrases
        hits = sum(1 for kw in kw_set if kw in question.lower() or kw in q_tokens)
        score = round(hits / max(len(kw_set), 1), 2)
        if score > best_score:
            best_score = score
            best_entry = entry

    if best_entry and best_score >= 0.25:
        return {
            "matched_kb_id": best_entry["id"],
            "confidence": best_score,
            "status": "AUTO_APPROVED" if best_score >= 0.40 else "NEEDS_GRC_REVIEW",
            "frameworks": "; ".join(best_entry["frameworks"]),
            "draft_response": best_entry["standard_response"].strip(),
        }

    return {
        "matched_kb_id": "NONE",
        "confidence": 0.0,
        "status": "MANUAL_SME_REQUIRED",
        "frameworks": "N/A",
        "draft_response": "Flagged for manual GRC Engineer review (no high-confidence KB match).",
    }


def process_questionnaire(input_csv: Path, kb_path: Path, output_csv: Path) -> dict:
    kb_entries = load_knowledge_base(kb_path)
    results = []

    with input_csv.open(mode="r", encoding="utf-8") as infile:
        reader = csv.DictReader(infile)
        for row in reader:
            match = match_question(row["question_text"], kb_entries)
            results.append({
                "question_id": row["question_id"],
                "category": row["category"],
                "question_text": row["question_text"],
                **match,
            })

    fieldnames = [
        "question_id",
        "category",
        "question_text",
        "matched_kb_id",
        "confidence",
        "status",
        "frameworks",
        "draft_response",
    ]
    with output_csv.open(mode="w", encoding="utf-8", newline="") as outfile:
        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    auto_count = sum(1 for r in results if r["status"] != "MANUAL_SME_REQUIRED")
    return {"total": len(results), "automated": auto_count, "manual": len(results) - auto_count}


def main():
    base = Path(__file__).parent
    summary = process_questionnaire(
        input_csv=base / "data" / "sample_rfp_questions.csv",
        kb_path=base / "data" / "knowledge_base.yaml",
        output_csv=base / "completed_questionnaire.csv",
    )
    print(
        f"Questionnaire Automation Complete: {summary['automated']}/{summary['total']} "
        f"answered automatically ({summary['manual']} flagged for manual SME review)."
    )


if __name__ == "__main__":
    main()