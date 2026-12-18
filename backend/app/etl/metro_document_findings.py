from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

import pdfplumber

ROOT = Path(__file__).resolve().parents[3]
MANIFEST = ROOT / "data" / "sources" / "metro_evidence_sources.json"
STAGING = ROOT / "data" / "staging" / "metro_evidence"
OUTPUT = ROOT / "data" / "reports" / "metro_document_findings.csv"

TOPICS = {
    "alignment": ("alignment", "corridor", "route map", "km", "chainage"),
    "stations": ("station", "terminal", "interchange", "depot"),
    "progress": ("physical progress", "progress", "construction", "commissioned", "under construction"),
    "ridership": ("ridership", "passenger", "footfall", "daily average"),
    "funding": ("central assistance", "funds", "cost", "expenditure", "allocation"),
    "fleet": ("rolling stock", "trainset", "coach", "manufacturer", "contract"),
    "operations": ("operational", "opened", "revenue", "operating"),
}

def compact_words(text: str, limit: int = 20) -> str:
    words = re.sub(r"\s+", " ", text).strip().split()
    return " ".join(words[:limit])

def page_topic_score(text: str, terms: tuple[str, ...]) -> int:
    low = text.lower()
    return sum(low.count(term) for term in terms)


def relevant_snippet(text: str, topic: str, limit: int = 20) -> str:
    """Choose a short sentence containing a topic keyword; not a verified fact."""
    terms = TOPICS.get(topic, ())
    normalized = re.sub(r"\s+", " ", text).strip()
    sentences = re.split(r"(?<=[.!?])\s+|\n+", normalized)
    candidates = [
        sentence.strip()
        for sentence in sentences
        if sentence.strip() and any(term in sentence.lower() for term in terms)
    ]
    selected = max(
        candidates,
        key=lambda item: sum(item.lower().count(term) for term in terms),
        default=normalized,
    )
    return compact_words(selected, limit)

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ocr", action="store_true", help="OCR pages with no extractable text")
    parser.add_argument("--only", action="append", default=[], help="limit to a source id (repeatable)")
    args = parser.parse_args(argv)
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    sources = manifest["sources"]
    if args.only:
        unknown = set(args.only) - {source["id"] for source in sources}
        if unknown:
            parser.error(f"Unknown source id(s): {', '.join(sorted(unknown))}")
        selected_ids = set(args.only)
        sources = [source for source in sources if source["id"] in selected_ids]
    rows: list[dict[str, str]] = []
    missing: list[str] = []
    ocr_enabled = args.ocr
    for source in sources:
        folder = STAGING / source["id"]
        pdfs = sorted(folder.glob("*.pdf")) if folder.exists() else []
        if not pdfs:
            if source.get("acquisition_mode") == "direct_download":
                missing.append(source["id"])
            continue
        for path in pdfs:
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            try:
                pdf_context = pdfplumber.open(path)
            except Exception as exc:
                rows.append({
                    "source_id": source["id"],
                    "publisher": source.get("publisher", ""),
                    "document_title": source.get("title", ""),
                    "file_name": path.name,
                    "sha256": digest,
                    "page": "",
                    "topic": "document_parse_error",
                    "keyword_score": "0",
                    "evidence_snippet_max_20_words": compact_words(str(exc)),
                    "verification_status": "manual_review_required",
                    "source_url": source.get("download_url", ""),
                })
                continue
            with pdf_context as pdf:
                scored = []
                for page_no, page in enumerate(pdf.pages, start=1):
                    text = page.extract_text() or ""
                    if not text.strip() and ocr_enabled:
                        try:
                            import pytesseract
                            text = pytesseract.image_to_string(page.to_image(resolution=160).original)
                        except (ImportError, RuntimeError, OSError) as exc:
                            text = f"[OCR unavailable: {exc}]"
                    for topic, terms in TOPICS.items():
                        score = page_topic_score(text, terms)
                        if score:
                            scored.append((score, page_no, topic, text))
                # At most five concise page references per document; human verification remains mandatory.
                scored.sort(key=lambda item: (-item[0], item[1], item[2]))
                seen: set[tuple[int, str]] = set()
                selected = []
                for score, page_no, topic, text in scored:
                    key = (page_no, topic)
                    if key in seen:
                        continue
                    seen.add(key)
                    selected.append((score, page_no, topic, text))
                    if len(selected) == 5:
                        break
                if not selected:
                    selected = [(0, 1, "no_text_match", pdf.pages[0].extract_text() or "[No text extracted; likely scanned or image-only PDF]")]
                for score, page_no, topic, text in selected:
                    rows.append({
                        "source_id": source["id"],
                        "publisher": source.get("publisher", ""),
                        "document_title": source.get("title", ""),
                        "file_name": path.name,
                        "sha256": digest,
                        "page": str(page_no),
                        "topic": topic,
                        "keyword_score": str(score),
                        "evidence_snippet_max_20_words": relevant_snippet(text, topic),
                        "verification_status": "machine_extracted_human_review_required",
                        "source_url": source.get("download_url", ""),
                    })
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    fields = ["source_id", "publisher", "document_title", "file_name", "sha256", "page", "topic",
              "keyword_score", "evidence_snippet_max_20_words", "verification_status", "source_url"]
    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    status = {
        "sources_with_page_findings": len({row["source_id"] for row in rows}),
        "page_findings": len(rows),
        "direct_download_sources_missing": missing,
        "note": "Snippets are short discovery aids, not verified facts. Check the cited PDF page before promoting any data."
    }
    (OUTPUT.parent / "metro_document_findings_status.json").write_text(json.dumps(status, indent=2), encoding="utf-8")
    print(json.dumps(status, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
