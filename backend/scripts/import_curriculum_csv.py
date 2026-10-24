"""Import source-backed curriculum topic rows into SchoolOS as pending review.

This utility intentionally never marks imported rows verified. A school admin must
compare the rows against the cited official document and approve them in SchoolOS.
"""
from __future__ import annotations
import argparse, csv, hashlib, sqlite3, sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))
from app import main

ALLOWED_BOARDS = {"Telangana State Board", "Andhra Pradesh State Board"}
REQUIRED = {"board", "academic_year", "medium", "grade", "subject_code", "chapter_code", "chapter_name", "topic_code", "topic_name", "source_title", "source_url"}

def main_cli() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path)
    parser.add_argument("--review-note", default="Imported for human verification; not approved for AI generation.")
    args=parser.parse_args()
    if not args.csv_path.is_file(): parser.error(f"CSV file not found: {args.csv_path}")
    raw=args.csv_path.read_bytes(); digest=hashlib.sha256(raw).hexdigest()
    with args.csv_path.open("r",encoding="utf-8-sig",newline="") as fh:
        reader=csv.DictReader(fh)
        if not reader.fieldnames or not REQUIRED.issubset(set(reader.fieldnames)):
            parser.error("CSV must contain these columns: "+", ".join(sorted(REQUIRED)))
        rows=list(reader)
    if not rows: parser.error("CSV has no topic rows; refusing to create an empty curriculum source")
    with main.app_db() as con:
        source_ids={}; inserted=0; duplicates=0
        for row_num,row in enumerate(rows, start=2):
            row={k:(v or "").strip() for k,v in row.items() if k is not None}
            missing=[k for k in REQUIRED if not row.get(k)]
            if missing: parser.error(f"CSV row {row_num}: missing {', '.join(sorted(missing))}")
            if row["board"] not in ALLOWED_BOARDS: parser.error(f"CSV row {row_num}: unsupported board {row['board']!r}")
            try: grade=int(row["grade"])
            except ValueError: parser.error(f"CSV row {row_num}: grade must be an integer")
            if grade not in range(6,11): parser.error(f"CSV row {row_num}: only Classes 6–10 are supported")
            if not row["source_url"].startswith("https://"): parser.error(f"CSV row {row_num}: source_url must be HTTPS")
            if row["medium"].lower() not in {"english","telugu","urdu"}: parser.error(f"CSV row {row_num}: medium must be English, Telugu, or Urdu")
            key=(row["board"],row["academic_year"],row["medium"],row["source_title"],row["source_url"])
            if key not in source_ids:
                state="Telangana" if row["board"].startswith("Telangana") else "Andhra Pradesh"
                source=con.execute("SELECT id FROM curriculum_sources WHERE board=? AND academic_year=? AND medium=? AND source_title=? AND source_url=? AND source_hash=?",(*key,digest)).fetchone()
                if source: source_id=int(source["id"])
                else:
                    cur=con.execute("""INSERT INTO curriculum_sources(board,state,source_title,source_url,edition,provenance_type,academic_year,medium,verification_status,source_hash,notes)
                      VALUES(?,?,?,?,?,'official_import',?,?,'pending_review',?,?)""",(row["board"],state,row["source_title"],row["source_url"],row["academic_year"],row["academic_year"],row["medium"],digest,args.review_note))
                    source_id=cur.lastrowid
                source_ids[key]=source_id
            source_id=source_ids[key]
            grade_row=con.execute("SELECT id FROM grades WHERE grade_number=?",(grade,)).fetchone()
            subject=con.execute("SELECT id FROM subjects WHERE upper(subject_code)=upper(?)",(row["subject_code"],)).fetchone()
            if not grade_row: parser.error(f"CSV row {row_num}: grade {grade} is not configured in this database")
            if not subject: parser.error(f"CSV row {row_num}: unknown subject_code {row['subject_code']!r}")
            exists=con.execute("SELECT id FROM curriculum_catalog WHERE source_id=? AND grade_id=? AND subject_id=? AND topic_code=?",(source_id,grade_row["id"],subject["id"],row["topic_code"])).fetchone()
            if exists: duplicates+=1; continue
            con.execute("""INSERT INTO curriculum_catalog(source_id,grade_id,subject_id,chapter_code,chapter_name,topic_code,topic_name,verification_status,reviewer,verified_at,teacher_approved,approved_for_paper_generation)
              VALUES(?,?,?,?,?,?,?,'pending_review',NULL,NULL,0,0)""",(source_id,grade_row["id"],subject["id"],row["chapter_code"],row["chapter_name"],row["topic_code"],row["topic_name"]))
            inserted+=1
        first_source=next(iter(source_ids.values()))
        con.execute("INSERT INTO curriculum_import_audit(school_id,source_id,imported_by_role,file_name,row_count,notes) VALUES(NULL,?,'import_script',?,?,?)",(first_source,args.csv_path.name,inserted,f"sha256={digest}; pending review; {args.review_note}"))
    print(f"Imported {inserted} pending-review topics from {len(source_ids)} source record(s); skipped {duplicates} duplicates.")
    print(f"CSV SHA-256: {digest}")
    print("No imported topic was approved for AI generation. Review source documents and approve explicitly in SchoolOS.")
    return 0

if __name__ == "__main__": raise SystemExit(main_cli())
