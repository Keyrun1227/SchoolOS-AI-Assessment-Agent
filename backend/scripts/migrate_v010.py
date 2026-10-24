"""Run additive SchoolOS migrations and seed local curriculum preview data."""
import sys
from pathlib import Path
BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))
from app import main
from scripts.seed_curriculum_preview import seed as seed_curriculum_preview

with main.app_db() as con:
    result = con.execute("PRAGMA integrity_check").fetchone()[0]
    if result != "ok":
        raise SystemExit(f"Database integrity check failed: {result}")
    print(f"SchoolOS schema migration completed; database integrity: {result}; path: {main.DB_PATH}")

summary = seed_curriculum_preview()
print("Curriculum preview seed:")
for key, value in summary.items():
    print(f"  {key}: {value}")
print("NOTE: seeded records are preview data and are NOT approved official syllabus records.")
