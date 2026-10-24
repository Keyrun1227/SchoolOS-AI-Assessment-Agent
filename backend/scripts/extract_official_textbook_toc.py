"""Download an official AP/TS textbook PDF and extract candidate contents headings.

This is an assisted-import step, not an automatic syllabus approval step. The output
CSV is a draft for human correction; feed it through import_curriculum_csv.py, which
keeps all imported records pending review until an authorised school admin approves them.
"""
from __future__ import annotations
import argparse, csv, re, sys, urllib.request
from pathlib import Path

ALLOWED_HOSTS = {
    "scert.telangana.gov.in", "www.scert.telangana.gov.in",
    "cse.ap.gov.in", "samagrashiksha.ap.gov.in", "scert.ap.gov.in",
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf-url", required=True, help="Direct HTTPS URL to the official textbook PDF")
    parser.add_argument("--board", required=True, choices=["Telangana State Board", "Andhra Pradesh State Board"])
    parser.add_argument("--academic-year", required=True, help="Edition/year printed in the source, not the current school year by assumption")
    parser.add_argument("--medium", required=True, choices=["English", "Telugu", "Urdu"])
    parser.add_argument("--grade", required=True, type=int, choices=range(6, 11))
    parser.add_argument("--subject-code", required=True, help="Existing SchoolOS subject code, e.g. SCI")
    parser.add_argument("--source-title", required=True, help="Official book title and edition")
    parser.add_argument("--output-csv", required=True, type=Path)
    parser.add_argument("--pages", type=int, default=20, help="Number of leading pages to inspect (default 20)")
    args = parser.parse_args()

    from urllib.parse import urlparse
    parsed = urlparse(args.pdf_url)
    if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HOSTS:
        parser.error("Only direct HTTPS PDFs hosted on an allowlisted official AP/TS education domain are accepted")
    try:
        request = urllib.request.Request(args.pdf_url, headers={"User-Agent": "SchoolOS-Curriculum-Importer/1.0"})
        with urllib.request.urlopen(request, timeout=45) as response:
            payload = response.read(40 * 1024 * 1024 + 1)
        if len(payload) > 40 * 1024 * 1024:
            parser.error("PDF exceeds the 40 MB import safety limit")
    except Exception as exc:
        parser.error(f"Could not fetch the official PDF: {exc}")

    try:
        import fitz
        doc = fitz.open(stream=payload, filetype="pdf")
    except Exception as exc:
        parser.error(f"Could not parse the PDF: {exc}")
    text = "\n".join(doc[i].get_text("text") for i in range(min(max(args.pages, 1), len(doc))))
    # Candidate heading extraction is deliberately conservative and remains pending review.
    candidates = []
    for raw in text.splitlines():
        line = re.sub(r"\s+", " ", raw).strip(" \t.·|—–-")
        if len(line) < 4 or len(line) > 140:
            continue
        if re.search(r"^(?:index|contents|chapter|lesson|unit|page|periods?|month|government|textbook|class|medium|subject)\b", line, re.I):
            continue
        match = re.match(r"^(?:(?:chapter|lesson|unit)\s*)?(\d{1,2})[.)\-:]?\s+([A-Z][^\d]{3,110}?)\s*(?:\.{2,}|\s{2,}\d{1,3})?$", line, re.I)
        if match:
            number, title = match.group(1), match.group(2).strip(" .:-")
            if title and not any(x[0] == number and x[1].casefold() == title.casefold() for x in candidates):
                candidates.append((number, title))
    if not candidates:
        # Keep the extraction evidence so the user can manually build the CSV rather than
        # silently generating made-up chapters from a PDF whose index layout is unfamiliar.
        evidence = args.output_csv.with_suffix(".extracted-text.txt")
        evidence.parent.mkdir(parents=True, exist_ok=True)
        evidence.write_text(text, encoding="utf-8")
        parser.error(f"No confident chapter headings found. Extracted text saved to {evidence}; review the book index manually.")

    args.output_csv.parent.mkdir(parents=True, exist_ok=True)
    fields = ["board", "academic_year", "medium", "grade", "subject_code", "chapter_code", "chapter_name", "topic_code", "topic_name", "source_title", "source_url"]
    with args.output_csv.open("w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields); writer.writeheader()
        for number, title in candidates:
            # Chapter title is only a provisional coarse-grained topic; a human must add
            # subtopics/learning outcomes and confirm page references before approval.
            code = f"CH{int(number):02d}"
            writer.writerow({"board": args.board, "academic_year": args.academic_year, "medium": args.medium,
                "grade": args.grade, "subject_code": args.subject_code, "chapter_code": code,
                "chapter_name": title, "topic_code": code + "-TOPIC-1", "topic_name": title,
                "source_title": args.source_title, "source_url": args.pdf_url})
    print(f"Extracted {len(candidates)} candidate chapter headings to {args.output_csv}")
    print("IMPORTANT: candidates are not official until a reviewer compares them with the PDF and approves the imported rows.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
