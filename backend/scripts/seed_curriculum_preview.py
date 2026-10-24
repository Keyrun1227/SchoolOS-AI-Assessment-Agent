"""Seed source-linked curriculum preview records for local assessment workflow testing.

These are chapter-level preview records assembled from public AP/TS textbook catalogues
and publicly indexed textbook contents. They are deliberately NOT marked official/verified.
They can populate the demo selector and provide scoped context to draft generation only.
"""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))
from app import main

TS_URL = "https://scert.telangana.gov.in/Home.aspx/Pdf/Displaycontent.aspx?encry=Z+4YBPX+caUE5uiQSu6xdg%3D%3D"
AP_URL = "https://cse.ap.gov.in/textBooksDownloadingPagetitleWise"

SCIENCE = {
6: [
"What is Science?", "Our Food", "Materials and Things", "Separation of Substances", "Changes Around Us",
"Plants: Parts and Functions", "Living and Non-living Things", "Animal Habitats", "Our Body and Health",
"Motion and Measurement", "Light, Shadows and Reflections", "Electric Circuits", "Playing with Magnets",
"Water in Our Life", "Air Around Us", "Rain and Weather"],
7: [
"Food Components", "Acids and Bases", "Fibre to Fabric", "Heat", "Weather and Climate",
"Respiration in Organisms", "Transportation in Animals and Plants", "Reproduction in Plants", "Motion and Time",
"Electric Current and Its Effects", "Light", "Forests and Our Environment", "Wastewater Management",
"Nutrition in Plants", "Nutrition in Animals", "Physical and Chemical Changes", "Soil and Water"],
8: [
"Force", "Friction", "Synthetic Fibres and Plastics", "Metals and Non-Metals", "Sound", "Reflection of Light",
"Heat Transfer", "Electric Current", "Some Natural Phenomena", "Stars and the Solar System",
"Cell: Structure and Functions", "Microorganisms", "Reproduction in Plants", "Reproduction in Animals",
"Adolescence", "Food Production and Management", "Ecosystems and Conservation"],
9: [
"Matter Around Us", "Is Matter Around Us Pure?", "Atoms and Molecules", "Structure of the Atom", "Motion",
"Force and Laws of Motion", "Gravitation", "Work and Energy", "Sound", "Why Do We Fall Ill?",
"The Fundamental Unit of Life", "Tissues", "Diversity in Living Organisms", "Natural Resources",
"Improvement in Food Resources", "Life Processes and Health"],
10: [
"Chemical Reactions and Equations", "Acids, Bases and Salts", "Metals and Non-Metals", "Carbon and Its Compounds",
"Periodic Classification of Elements", "Life Processes", "Control and Coordination", "How Do Organisms Reproduce?",
"Heredity and Evolution", "Light: Reflection and Refraction", "The Human Eye and the Colourful World", "Electricity",
"Magnetic Effects of Electric Current", "Sources of Energy", "Our Environment", "Sustainable Management of Natural Resources"]
}

MATHS = {
6: ["Knowing Our Numbers", "Whole Numbers", "Playing with Numbers", "Basic Geometrical Ideas", "Understanding Elementary Shapes", "Integers", "Fractions", "Decimals", "Data Handling", "Mensuration", "Algebra", "Ratio and Proportion", "Symmetry", "Practical Geometry"],
7: ["Integers", "Fractions and Decimals", "Data Handling", "Simple Equations", "Lines and Angles", "The Triangle and Its Properties", "Comparing Quantities", "Rational Numbers", "Perimeter and Area", "Algebraic Expressions", "Exponents and Powers", "Symmetry", "Visualising Solid Shapes", "Practical Geometry", "Congruence of Triangles"],
8: ["Rational Numbers", "Linear Equations in One Variable", "Understanding Quadrilaterals", "Practical Geometry", "Data Handling", "Squares and Square Roots", "Cubes and Cube Roots", "Comparing Quantities", "Algebraic Expressions and Identities", "Visualising Solid Shapes", "Mensuration", "Exponents and Powers", "Direct and Inverse Proportions", "Factorisation", "Introduction to Graphs", "Playing with Numbers"],
9: ["Number Systems", "Polynomials", "Coordinate Geometry", "Linear Equations in Two Variables", "Introduction to Euclid's Geometry", "Lines and Angles", "Triangles", "Quadrilaterals", "Areas of Parallelograms and Triangles", "Circles", "Heron's Formula", "Surface Areas and Volumes", "Statistics", "Probability"],
10: ["Real Numbers", "Sets", "Polynomials", "Pair of Linear Equations in Two Variables", "Quadratic Equations", "Progressions", "Coordinate Geometry", "Similar Triangles", "Tangents and Secants to a Circle", "Mensuration", "Trigonometry", "Applications of Trigonometry", "Probability", "Statistics"]
}

# A few subtopics are included only where a public Telangana syllabus/activity document
# explicitly lists them. Other chapter entries remain selectable as a whole chapter.
SUBTOPICS = {
("TS", 8, "Force"): ["What is force", "Types of forces", "Contact force", "Force of friction", "Net force", "Pressure"],
("TS", 8, "Friction"): ["Types of friction", "Factors affecting friction", "Increasing and reducing friction", "Fluid friction"],
("TS", 8, "Synthetic Fibres and Plastics"): ["Natural and synthetic fibres", "Nylon, rayon, acrylic and polyester", "Types of plastics", "Plastics and the environment", "Reduce, reuse and recycle"]
}

SUBJECTS = {"SCI": (4, "General Science"), "MATH": (1, "Mathematics")}

def seed() -> dict:
    inserted = 0
    boards = [
        ("Telangana State Board", "Telangana", TS_URL, "SCERT Telangana syllabus and e-textbook repository"),
        ("Andhra Pradesh State Board", "Andhra Pradesh", AP_URL, "AP Department of School Education title-wise textbook catalogue"),
    ]
    with main.app_db() as con:
        for board, state, url, title in boards:
            source_title = f"{title} — curriculum preview dataset"
            source = con.execute("SELECT id FROM curriculum_sources WHERE board=? AND source_title=? AND edition='2026-27-preview'", (board, source_title)).fetchone()
            if source:
                source_id = int(source["id"])
            else:
                notes = ("Development preview assembled from publicly available state textbook catalogue/index pages and indexed textbook contents. "
                         "Chapter names are candidates for workflow testing, not an edition-by-edition verified official syllabus. "
                         "Subtopic detail is present only where explicitly listed in an indexed source. Review against the exact 2026-27 textbook before production use.")
                cur = con.execute("""INSERT INTO curriculum_sources(board,state,source_title,source_url,edition,provenance_type,academic_year,medium,verification_status,notes)
                    VALUES(?,?,?,?,?,'demo_reference','2026-27','English','demo_reference',?)""",
                    (board,state,source_title,url,"2026-27-preview",notes))
                source_id = int(cur.lastrowid)
            state_key = "TS" if state == "Telangana" else "AP"
            for grade_num in range(6, 11):
                grade = con.execute("SELECT id FROM grades WHERE grade_number=?", (grade_num,)).fetchone()
                if not grade:
                    continue
                for subject_code, (subject_id, subject_name) in SUBJECTS.items():
                    if subject_code == "SCI":
                        chapters = SCIENCE[grade_num]
                    else:
                        chapters = MATHS[grade_num]
                    for index, chapter in enumerate(chapters, 1):
                        subtopics = SUBTOPICS.get((state_key, grade_num, chapter), [])
                        topics = subtopics or ["Entire chapter"]
                        chapter_code = f"{subject_code}-{grade_num}-{index:02d}"
                        for topic_index, topic in enumerate(topics, 1):
                            topic_code = f"{chapter_code}-T{topic_index:02d}"
                            exists = con.execute("SELECT id FROM curriculum_catalog WHERE source_id=? AND grade_id=? AND subject_id=? AND topic_code=?", (source_id, grade["id"], subject_id, topic_code)).fetchone()
                            if exists:
                                continue
                            con.execute("""INSERT INTO curriculum_catalog(source_id,grade_id,subject_id,chapter_code,chapter_name,topic_code,topic_name,verification_status,reviewer,verified_at,teacher_approved,approved_for_paper_generation)
                                VALUES(?,?,?,?,?,?,?,'demo_reference',NULL,NULL,0,0)""",
                                (source_id,grade["id"],subject_id,chapter_code,chapter,topic_code,topic))
                            inserted += 1
        total = con.execute("SELECT COUNT(*) FROM curriculum_catalog cc JOIN curriculum_sources cs ON cs.id=cc.source_id WHERE cs.provenance_type='demo_reference'").fetchone()[0]
    return {"inserted": inserted, "total_preview_topics": int(total), "boards": [x[0] for x in boards], "grades": "6-10", "subjects": [x[1][1] for x in SUBJECTS.items()], "status": "demo_reference_not_officially_verified"}

if __name__ == "__main__":
    print(json.dumps(seed(), indent=2))
