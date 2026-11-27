from pathlib import Path
import pandas as pd

from config import (
    MAJOR_LABELS,
    DEADLINE_LABELS,
    STUDY_LABELS,
    GRADE_LABELS,
)


ROOT = Path(__file__).resolve().parent
RAW_PATH = ROOT / "data-raw" / "survey_raw.csv"
CLEAN_PATH = ROOT / "data" / "survey_clean.csv"

RATING_COLUMNS = [
    "stress_level_exam_heavy",
    "fairness_exam_heavy",
    "fairness_non_exam",
    "control_exam_heavy",
    "competing_deadlines",
]


def clean_major(value):
    codes = [item.strip() for item in str(value).split(",") if item.strip()]
    labels = []
    for code in codes:
        if code not in MAJOR_LABELS:
            raise ValueError(f"Unknown major code: {code}")
        labels.append(MAJOR_LABELS[code])
    return labels, ", ".join(labels)


def main():
    if not RAW_PATH.exists():
        raise FileNotFoundError(
            f"Raw survey file not found at {RAW_PATH}. It is intentionally excluded from git."
        )

    raw = pd.read_csv(RAW_PATH)
    if "studentID" not in raw.columns:
        raise ValueError("Raw data must contain studentID so it can be removed explicitly.")

    raw = raw.drop(columns=["studentID"])
    if len(raw) != 66:
        raise ValueError(f"Expected 66 responses, found {len(raw)}.")
    if raw.isna().any().any():
        raise ValueError("Clean data validation failed: missing values found.")

    major_lists = []
    major_text = []
    for value in raw["prog_of_study"]:
        codes, text = clean_major(value)
        major_lists.append("|".join(codes))
        major_text.append(text)

    clean = raw.copy()
    clean.insert(0, "respondent_id", range(1, len(clean) + 1))
    clean["major_list"] = major_lists
    clean["major_text"] = major_text
    clean["course_load"] = clean["courses_per_semester"].apply(
        lambda value: "4 or fewer" if value <= 4 else "5 or more"
    )
    clean["deadline_label"] = clean["deadline_distribution"].map(DEADLINE_LABELS)
    clean["study_label"] = clean["study_routine"].map(STUDY_LABELS)
    clean["expected_grade_exam_label"] = clean["expected_grade_exam_heavy"].map(GRADE_LABELS)
    clean["expected_grade_non_exam_label"] = clean["expected_grade_non_exam"].map(GRADE_LABELS)

    for column in RATING_COLUMNS:
        values = pd.to_numeric(clean[column], errors="raise")
        if not values.between(1, 10).all():
            raise ValueError(f"{column} contains a rating outside 1 to 10.")

    code_mappings = {
        "deadline_distribution": set(DEADLINE_LABELS),
        "study_routine": set(STUDY_LABELS),
        "expected_grade_exam_heavy": set(GRADE_LABELS),
        "expected_grade_non_exam": set(GRADE_LABELS),
    }
    for column, allowed in code_mappings.items():
        if not set(clean[column].dropna().astype(int)).issubset(allowed):
            raise ValueError(f"{column} contains an unknown code.")

    if "studentID" in clean.columns:
        raise ValueError("Privacy check failed: studentID was retained.")

    CLEAN_PATH.parent.mkdir(parents=True, exist_ok=True)
    clean.to_csv(CLEAN_PATH, index=False)
    print(f"Wrote {len(clean)} anonymized responses to {CLEAN_PATH}")


if __name__ == "__main__":
    main()
